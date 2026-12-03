"""Pack fixed-size labels and check visible text during a Matplotlib export."""

from copy import copy
from math import cos, isfinite, radians, sin
from pathlib import Path
import re
from tempfile import TemporaryDirectory


def find_overlaps(boxes, *, tolerance=0.15, limit=8):
    """Find intersections between label boxes in points, with optional rotated bounds."""
    if len(boxes) < 2:
        return []

    # Choose the axis with less average occupancy. Long columns and rows
    # then keep few boxes active, even when they contain thousands of labels.
    def occupancy(axis):
        span = max(box[axis + 2] for box in boxes) - min(box[axis] for box in boxes)
        return sum(box[axis + 2] - box[axis] for box in boxes) / span if span else float("inf")

    along, across = (1, 2) if occupancy(1) <= occupancy(2) else (2, 1)
    active = []
    overlaps = []
    for box in sorted(boxes, key=lambda item: item[along]):
        active = [other for other in active if other[along + 2] > box[along] + tolerance]
        for other in active:
            depth = min(box[across + 2], other[across + 2]) - max(box[across], other[across])
            if (depth > tolerance and box[along + 2] - box[along] > tolerance
                    and (len(box) == len(other) == 5 or _rotated_overlap(box, other, tolerance))):
                overlaps.append((other[0], box[0]))
                if len(overlaps) == limit:
                    return overlaps
        active.append(box)
    return overlaps


def _rotated_overlap(first, second, tolerance):
    def shape(box):
        x0, y0, x1, y1 = box[1:5]
        width, height, cosine, sine = box[5] if len(box) > 5 else (x1 - x0, y1 - y0, 1, 0)
        return (x0 + x1) / 2, (y0 + y1) / 2, width / 2, height / 2, cosine, sine

    a, b = shape(first), shape(second)

    def radius(shape, u, v):
        _, _, width, height, cosine, sine = shape
        return width * abs(u * cosine + v * sine) + height * abs(v * cosine - u * sine)

    for _, _, _, _, cosine, sine in (a, b):
        for u, v in ((cosine, sine), (-sine, cosine)):
            distance = abs((a[0] - b[0]) * u + (a[1] - b[1]) * v)
            if radius(a, u, v) + radius(b, u, v) - distance <= tolerance:
                return False
    return True


def text_problems(boxes, page, *, tolerance=0.15):
    """Describe overlaps and out-of-page labels using a bounded number of examples."""
    problems = [f"{left!r} overlaps {right!r}" for left, right in find_overlaps(boxes, tolerance=tolerance)]
    outside = [box[0] for box in boxes
               if box[1] < page[0] - tolerance or box[2] < page[1] - tolerance
               or box[3] > page[2] + tolerance or box[4] > page[3] + tolerance]
    problems.extend(f"{label!r} extends beyond the page" for label in outside[:8])
    return problems


def pack_labels(labels, *, direction="vertical", gap_pt=2, align=None):
    """Build a measured OffsetBox from (text, Text keyword arguments) pairs."""
    from matplotlib.offsetbox import HPacker, TextArea, VPacker

    if direction not in ("vertical", "horizontal") or not isfinite(gap_pt) or gap_pt < 0:
        raise ValueError("Use a vertical or horizontal direction and a nonnegative gap in points")
    children = [TextArea(text, textprops=properties) for text, properties in labels]
    packer = VPacker if direction == "vertical" else HPacker
    if align is None:
        align = "left" if direction == "vertical" else "center"
    return packer(children=children, sep=gap_pt, pad=0, align=align)


def _visible_text(artist, Axis, Text):
    if not artist.get_visible() or artist.get_alpha() == 0:
        return
    if isinstance(artist, Text):
        if artist.get_text().strip():
            yield artist
        return
    if isinstance(artist, Axis):
        if artist.axes.axison:
            yield from _visible_text(artist.label, Axis, Text)
            yield from _visible_text(artist.offsetText, Axis, Text)
            low, high = sorted(artist.get_view_interval())
            margin = 1e-10 * (high - low)
            for locations, ticks in ((artist.get_majorticklocs, artist.get_major_ticks),
                                     (artist.get_minorticklocs, artist.get_minor_ticks)):
                values = locations()
                for location, tick in zip(values, ticks(len(values))):
                    if tick.get_visible() and low - margin <= location <= high + margin:
                        yield from _visible_text(tick.label1, Axis, Text)
                        yield from _visible_text(tick.label2, Axis, Text)
        return
    for child in artist.get_children():
        yield from _visible_text(child, Axis, Text)


_PANEL_PREFIX = re.compile(r"^(?:(?:[A-Z]\)|\([A-Z]\)|[A-Z]\s*[·•]|[A-Z]\.(?=\s+[A-Z]))\s+|[A-Z][ \t]{2,})\S")
_DECORATIVE_DOT = re.compile(r"(?<!\S)[·•.](?!\S)|(?<=\w{4})\.$")
_OMIT_TEXT_ROLES = {"subtitle", "panel_tag", "caption", "footer"}


def heading_has_decoration(text):
    text = text.strip()
    return bool(_PANEL_PREFIX.search(text) or _DECORATIVE_DOT.search(text))


def save_figure(figure, path, *, ignore_text=(), colored_text=(), text_roles=None, **save_options):
    """Check native text on savefig's own draw and publish only a passing file."""
    from matplotlib.axis import Axis
    from matplotlib.colors import to_rgba
    from matplotlib.text import Annotation, Text

    path = Path(path)
    if save_options.get("format") is None:
        save_options["format"] = path.suffix.removeprefix(".") or figure.canvas.get_default_filetype()
        if not path.suffix:
            path = path.with_suffix("." + save_options["format"])
    ignored = set(ignore_text)
    colored = set(colored_text)
    roles = {getattr(figure, "_suptitle", None): "title"}
    roles.update({axes.title: "heading" for axes in figure.axes})
    if text_roles:
        roles.update(text_roles)
    problems = None

    def check(event):
        nonlocal problems
        renderer = event.renderer
        pixels_per_pt = renderer.points_to_pixels(1)
        boxes, clipped, style = [], [], []
        titles = 0
        page = tuple(value / pixels_per_pt for value in figure.bbox.extents)
        for artist in dict.fromkeys(_visible_text(figure, Axis, Text)):
            if isinstance(artist, Annotation) and not artist._check_xy(renderer):
                continue
            label = artist.get_text()
            role = roles.get(artist)
            if len(style) < 8:
                if role in _OMIT_TEXT_ROLES:
                    style.append(f"Omit {role} {label!r}")
                elif role in ("title", "heading") and heading_has_decoration(label):
                    style.append(f"Use a short heading without decorative punctuation or numbering: {label!r}")
                if artist not in colored:
                    color, alpha = artist.get_color(), artist.get_alpha()
                    black = isinstance(color, str) and color in ("black", "#000000", "k")
                    if alpha not in (None, 1) or (not black and to_rgba(color, alpha=alpha) != (0, 0, 0, 1)):
                        style.append(f"Use black text for {label!r} or declare its intended color")
            measured = artist
            if artist.get_wrap():
                measured = copy(artist)
                measured.stale_callback = None
                measured.set_text(artist._get_wrapped_text())
            # The Text extent of an Annotation excludes its leader line.
            bounds = Text.get_window_extent(measured, renderer).extents
            if all(isfinite(value) for value in bounds) and bounds[2] > bounds[0] and bounds[3] > bounds[1]:
                box = (label, *(value / pixels_per_pt for value in bounds))
                if role == "title":
                    titles += 1
                    if abs((box[1] + box[3] - page[0] - page[2]) / 2) > 1:
                        style.append(f"Center the main title on the exported canvas: {label!r}")
                if artist in ignored:
                    continue
                rotation = artist.get_rotation()
                if rotation % 90:
                    flat = copy(measured)
                    flat.stale_callback = None
                    flat.set_rotation(0)
                    width, height = Text.get_window_extent(flat, renderer).size / pixels_per_pt
                    angle = radians(rotation)
                    box += ((width, height, cos(angle), sin(angle)),)
                boxes.append(box)
                clip = artist.get_clip_box() if artist.get_clip_on() else None
                if clip is not None and len(clipped) < 8:
                    left, bottom, right, top = clip.extents / pixels_per_pt
                    if box[1] < left - .15 or box[2] < bottom - .15 or box[3] > right + .15 or box[4] > top + .15:
                        clipped.append(f"{label!r} extends beyond its clipping rectangle")
        if titles > 1:
            style.append("Use a single main title for the figure")
        problems = text_problems(boxes, page) + clipped + style

    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".plot-", dir=path.parent) as temporary:
        candidate = Path(temporary) / path.name
        callback = figure.canvas.mpl_connect("draw_event", check)
        try:
            figure.savefig(candidate, **save_options)
        finally:
            figure.canvas.mpl_disconnect(callback)
        if problems is None:
            raise RuntimeError("The output backend supplied no figure draw for text verification")
        if problems:
            raise ValueError("Text layout: " + " | ".join(problems))
        candidate.replace(path)
    return path
