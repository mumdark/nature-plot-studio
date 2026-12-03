"""Read page geometry, text sizes and representative labels from exported PDFs."""

import argparse
from collections import defaultdict
from itertools import groupby
import math
from operator import itemgetter
from pathlib import Path
import sys
import unicodedata

from text_layout import heading_has_decoration, text_problems


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def size_list(sizes):
    ordered = sorted({round(size, 2) for size in sizes})
    if len(ordered) > 8:
        return f"{ordered[0]:g}–{ordered[-1]:g} ({len(ordered)} sizes)"
    return ", ".join(f"{size:g}" for size in ordered)


def _trace_runs(page):
    """Separate detached labels in batched PDF text drawing operations."""
    visible = (span for span in page.get_texttrace() if span["type"] in (0, 1) and span["opacity"] > 0)
    for _, spans in groupby(visible, key=itemgetter("seqno")):
        run = []
        previous = None
        for span in spans:
            cosine, sine = span["dir"]
            height = span["size"]
            c, s = abs(cosine), abs(sine)
            color = span["color"]
            black = span["opacity"] >= 0.9999 and (max(color) if isinstance(color, tuple) else color) <= 0.0001
            for codepoint, _, (x, y), bbox in span["chars"]:
                char = chr(codepoint)
                along = x * cosine + y * sine
                across = y * cosine - x * sine
                if previous is not None:
                    old_dir, old_along, old_across, old_end = previous
                    if (old_dir != span["dir"] or abs(across - old_across) > 0.5
                            or (not unicodedata.combining(char) and along < old_along - 0.15)
                            or along - old_end > max(2, height * 0.5)):
                        yield run
                        run = []
                run.append((char, span["font"], height, bbox, span["dir"], black))
                x0, y0, x1, y1 = bbox
                width = c * (x1 - x0 - s * height) + s * (y1 - y0 - c * height)
                previous = (span["dir"], along, across, along + max(0, width))
        if run:
            yield run


def traced_text(page):
    """Return contiguous text and its geometry for one pass of PDF inspection."""
    for run in _trace_runs(page):
        text = "".join(char[0] for char in run)
        if text.strip():
            rendered = [{"font": font, "size": size, "black": black, "text": "".join(char[0] for char in chars)}
                        for (font, size, black), chars in groupby(run, key=itemgetter(1, 2, 5))]
            left, bottom, right, top = zip(*(char[3] for char in run))
            box = (text, min(left), min(bottom), max(right), max(top))
            cosine, sine = run[0][4]
            height = run[0][2]
            if abs(cosine * sine) > 1e-6 and all(char[2] == height for char in run):
                # The trace projects a font-size-high rectangle onto page coordinates.
                c, s = abs(cosine), abs(sine)
                width = c * (box[3] - box[1] - s * height) + s * (box[4] - box[2] - c * height)
                if width > 0:
                    box += ((width, height, cosine, sine),)
            yield rendered, box


def inspect(fitz, path, target_width, labels, min_text_pt=None, check_overlap=False,
            page_title=None, allow_colored_title=False):
    print(path)
    found = {label: [] for label in labels}
    text_size_ok = True
    with fitz.open(path) as document:
        if not document.is_pdf or document.needs_pass or not len(document):
            raise ValueError("Expected a readable, unencrypted PDF with at least one page")
        for page in document:
            width = page.rect.width * 25.4 / 72
            height = page.rect.height * 25.4 / 72
            number = page.number + 1
            scale = target_width / width if target_width is not None else 1
            print(f"  page {number}: {width:.1f} × {height:.1f} mm")
            sizes = defaultdict(set)
            lines = []
            undersized = {}
            undersized_count = 0
            if check_overlap or (page_title and number == 1):
                groups = list(traced_text(page))
                boxes = [box for _, box in groups]
                page_bounds = page.rect * page.derotation_matrix
                problems = text_problems(boxes, tuple(page_bounds)) if check_overlap else []
                if not boxes:
                    problems.append("No extractable text geometry. Use the source renderer to verify text.")
                if page_title and number == 1:
                    matches = [(spans, box) for spans, box in groups if normalize(box[0]) == normalize(page_title)]
                    if len(matches) != 1:
                        problems.append(f"Expected one visible main title {page_title!r}, found {len(matches)}")
                    else:
                        spans, box = matches[0]
                        title_rect = fitz.Rect(box[1:5]) * page.rotation_matrix
                        if abs((title_rect.x0 + title_rect.x1 - page.rect.width) / 2) > 1:
                            problems.append(f"Center the main title on the exported canvas: {page_title!r}")
                        if not allow_colored_title and not all(span["black"] for span in spans):
                            problems.append(f"Use black text for the main title {page_title!r}")
                        if heading_has_decoration(page_title):
                            problems.append(f"Remove decorative punctuation or numbering from {page_title!r}")
                if problems:
                    text_size_ok = False
                    for problem in problems:
                        print(f"    Text layout: {problem}")
                text_lines = (spans for spans, _ in groups)
            else:
                flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
                text_lines = (line["spans"] for block in page.get_text("dict", flags=flags)["blocks"]
                              for line in block.get("lines", []))
            for spans in text_lines:
                line_text = normalize("".join(span["text"] for span in spans))
                lines.append(line_text)
                for span in spans:
                    sample = " ".join(span["text"].split())
                    if not sample:
                        continue
                    native_size = span["size"]
                    sizes[span["font"]].add(native_size)
                    effective_size = native_size * scale
                    # PDF dimensions and sizes are stored with limited precision.
                    if (min_text_pt is not None and effective_size < min_text_pt
                            and not math.isclose(effective_size, min_text_pt, rel_tol=1e-6)):
                        undersized_count += 1
                        undersized.setdefault((effective_size, native_size, sample), line_text)
            if not sizes:
                print("    No extractable text sizes. Inspect the rendered page.")
            for font, points in sorted(sizes.items()):
                report = f"    {font}: {size_list(points)} pt"
                if target_width is not None:
                    effective = (pt * scale for pt in points)
                    report += f" -> {size_list(effective)} pt at {target_width:g} mm"
                print(report)
            if min_text_pt is not None and not sizes:
                print(f"    Cannot verify the {min_text_pt:g} pt threshold on this page.")
                text_size_ok = False
            if undersized:
                basis = f"at {target_width:g} mm" if target_width is not None else "at native width"
                print(f"    {undersized_count} text spans below {min_text_pt:g} pt {basis}:")
                for effective, native, sample in sorted(undersized)[:5]:
                    line = undersized[(effective, native, sample)]
                    excerpt = line[:67] + "…" if len(line) > 68 else line
                    text = f"{excerpt!r}" if sample == line else f"within {excerpt!r}"
                    exported = f" (exported {native:.3g} pt)" if target_width is not None else ""
                    print(f"      {effective:.3g} pt{exported}: {text}")
                text_size_ok = False
            for label in found:
                if any(normalize(label) in line for line in lines):
                    found[label].append(number)
    for label, pages in found.items():
        result = ("page " + ", ".join(map(str, pages))) if pages else "unmatched; inspect the rendered label"
        print(f"  text {label!r}: {result}")
    return text_size_ok and all(found.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="+", type=Path)
    parser.add_argument("--width-mm", type=float, help="Intended reading width for each page")
    parser.add_argument("--min-text-pt", type=float, metavar="PT",
                        help="Flag extracted text below PT at the reading width (default: native page width)")
    parser.add_argument("--expect-text", action="append", default=[], metavar="LABEL",
                        help="Find this case-sensitive text within a line in each PDF (repeatable)")
    parser.add_argument("--check-overlap", action="store_true",
                        help="Check visible PDF text boxes for intersections and page-edge clipping")
    title_options = parser.add_mutually_exclusive_group()
    title_options.add_argument("--page-title", action="append", metavar="TITLE",
                               help="Check the main title on page 1 (one per PDF, with an empty value for untitled figures)")
    title_options.add_argument("--page-title-utf8", action="append", help=argparse.SUPPRESS)
    parser.add_argument("--allow-colored-title", action="store_true",
                        help="Permit an explicitly requested title color while still checking centering")
    args = parser.parse_args()
    if args.width_mm is not None and (not math.isfinite(args.width_mm) or args.width_mm <= 0):
        parser.error("--width-mm must be a finite positive number")
    if args.min_text_pt is not None and (not math.isfinite(args.min_text_pt) or args.min_text_pt <= 0):
        parser.error("--min-text-pt must be a finite positive number")
    if any(not normalize(text) for text in args.expect_text):
        parser.error("--expect-text needs a nonempty label")
    titles = args.page_title
    if args.page_title_utf8 is not None:
        try:
            titles = [bytes.fromhex(title).decode("utf-8") for title in args.page_title_utf8]
        except ValueError as error:
            parser.error(f"Invalid UTF-8 title: {error}")
    if titles is not None and len(titles) != len(args.pdf):
        parser.error("Supply one --page-title per PDF")
    try:
        import fitz
    except ImportError:
        parser.exit(2, "PyMuPDF is required for text readback. You can also inspect the rendered PDF visually.\n")
    success = True
    titles = titles or [None] * len(args.pdf)
    for path, title in zip(args.pdf, titles):
        try:
            if not inspect(fitz, path, args.width_mm, args.expect_text, args.min_text_pt, args.check_overlap,
                           title, args.allow_colored_title):
                success = False
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"  Cannot inspect {path}: {exc}", file=sys.stderr)
            success = False
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
