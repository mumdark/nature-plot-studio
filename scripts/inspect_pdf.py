"""Read page geometry, text sizes and representative labels from exported PDFs."""

import argparse
from collections import defaultdict
import math
from pathlib import Path
import sys
import unicodedata


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def size_list(sizes):
    ordered = sorted({round(size, 2) for size in sizes})
    if len(ordered) > 8:
        return f"{ordered[0]:g}–{ordered[-1]:g} ({len(ordered)} sizes)"
    return ", ".join(f"{size:g}" for size in ordered)


def inspect(fitz, path, target_width, labels, min_text_pt=None):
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
            flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
            for block in page.get_text("dict", flags=flags)["blocks"]:
                for line in block.get("lines", []):
                    spans = line["spans"]
                    line_text = "".join(span["text"] for span in spans)
                    lines.append(normalize(line_text))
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
                            undersized.setdefault((effective_size, native_size, sample), " ".join(line_text.split()))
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
    args = parser.parse_args()
    if args.width_mm is not None and (not math.isfinite(args.width_mm) or args.width_mm <= 0):
        parser.error("--width-mm must be a finite positive number")
    if args.min_text_pt is not None and (not math.isfinite(args.min_text_pt) or args.min_text_pt <= 0):
        parser.error("--min-text-pt must be a finite positive number")
    if any(not normalize(text) for text in args.expect_text):
        parser.error("--expect-text needs a nonempty label")
    try:
        import fitz
    except ImportError:
        parser.exit(2, "PyMuPDF is required for text readback. You can also inspect the rendered PDF visually.\n")
    success = True
    for path in args.pdf:
        try:
            if not inspect(fitz, path, args.width_mm, args.expect_text, args.min_text_pt):
                success = False
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"  Cannot inspect {path}: {exc}", file=sys.stderr)
            success = False
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
