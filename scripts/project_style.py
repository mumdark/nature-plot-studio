#!/usr/bin/env python3
"""Persist visual choices and resolve categorical colors for plotting scripts."""

import argparse
from contextlib import contextmanager
import json
from math import isfinite
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile


NATURE = (
    "#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F",
    "#8491B4", "#91D1C2", "#DC0000", "#7E6148", "#B09C85",
)
PAIRED = (
    "#A6CEE3", "#1F78B4", "#B2DF8A", "#33A02C", "#FB9A99",
    "#E31A1C", "#FDBF6F", "#FF7F00", "#CAB2D6", "#6A3D9A",
)
STYLE_DEFAULTS = {
    "font_family": "Helvetica",
    "font_fallback": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "body_pt": 8,
    "title_pt": 10,
    "axis_title_pt": 9,
    "legend_title_pt": 9,
    "spine_pt": 0.5,
    "major_tick_pt": 0.6,
    "major_tick_length_pt": 2,
    "tick_label_pad_pt": 1,
}
COLOR_SOURCES = {"user assignments", "source data", "agent assignments"}
COLOR_PRIORITY = {
    "user assignments": 5,
    "user palette": 5,
    "project palette": 4,
    "legacy protected": 4,
    "source data": 3,
    "agent assignments": 2,
}


def resolve_style(style):
    resolved = {**STYLE_DEFAULTS, **style}
    if "title_pt" in style and "legend_title_pt" not in style:
        # Older project styles used the figure title size for the legend heading.
        resolved["legend_title_pt"] = style["title_pt"]
    if resolved["font_family"] == "Helvetica with Arial/DejaVu Sans fallback":
        resolved["font_family"] = "Helvetica"
    return resolved


def paired_colors(count):
    """Interpolate the ten Paired anchors in RGB, as R colorRampPalette does."""
    anchors = [tuple(channel / 255 for channel in bytes.fromhex(color[1:])) for color in PAIRED]
    step = 1 / (len(anchors) - 1)
    knots = [i * step for i in range(len(anchors) - 1)] + [1.0]
    step = 1 / max(count - 1, 1)
    colors = []
    left = 0
    for i in range(count):
        position = 1.0 if count > 1 and i == count - 1 else i * step
        while left < len(anchors) - 2 and position >= knots[left + 1]:
            left += 1
        fraction = (position - knots[left]) / (knots[left + 1] - knots[left])
        channels = (int((a + (b - a) * fraction) * 255) for a, b in zip(anchors[left], anchors[left + 1]))
        colors.append("#" + "".join(f"{channel:02X}" for channel in channels))
    return colors


def hex_color(color):
    if not isinstance(color, str) or not re.fullmatch(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", color):
        raise ValueError(f"Expected a hex color (#RRGGBB or #RRGGBBAA), got {color!r}")
    return color.upper()


def existing_color_sources(entry, colors):
    saved = entry.get("color_sources", {})
    sources = entry.get("sources", [])
    if len(sources) == 1:
        legacy = sources[0]
    elif any(COLOR_PRIORITY.get(source, 0) >= 4 for source in sources):
        legacy = "legacy protected"
    else:
        legacy = "legacy"
    return {label: saved.get(label, legacy) for label in colors}


def update_categories(entry, update, warnings, project_palette=None):
    labels = update.get("labels", [])
    if not isinstance(labels, list) or any(not isinstance(label, str) for label in labels):
        raise ValueError("Categorical labels must be an array of strings")
    colors = dict(entry.get("colors", {}))
    origins = existing_color_sources(entry, colors)
    explicit = {label: hex_color(color) for label, color in update.get("colors", {}).items()}
    domain = list(dict.fromkeys([*colors, *labels, *explicit]))
    source = update.get("color_source", "user assignments")
    if explicit and source not in COLOR_SOURCES:
        raise ValueError(f"Unknown explicit color source: {source!r}")

    if "palette" in update:
        palette = update["palette"]
        if not isinstance(palette, list) or not palette:
            raise ValueError("An explicit palette must be a nonempty array of hex colors")
        entry["palette"] = [hex_color(color) for color in palette]
        entry["palette_name"] = update.get("palette_name", "user")
        colors = dict(zip(domain, entry["palette"]))
        origins = dict.fromkeys(colors, "user palette")
    if explicit and source == "user assignments":
        colors.update(explicit)
        origins.update(dict.fromkeys(explicit, source))

    custom = entry.get("palette", [])
    for label, color in zip(domain, custom):
        if label not in colors:
            colors[label] = color
            origins[label] = "user palette"

    if project_palette and not custom:
        missing = [label for label in domain if label not in colors]
        used = set(colors.values())
        available = [color for color in dict.fromkeys(project_palette["colors"]) if color not in used]
        inherited = dict(zip(missing, available))
        colors.update(inherited)
        origins.update(dict.fromkeys(inherited, "project palette"))

    if explicit and source != "user assignments":
        ignored = []
        for label, color in explicit.items():
            if COLOR_PRIORITY.get(origins.get(label), 0) > COLOR_PRIORITY[source]:
                if colors[label] != color:
                    ignored.append(label)
                continue
            colors[label] = color
            origins[label] = source
        if ignored:
            warnings.append(f"Kept higher-priority colors for {', '.join(ignored)}.")

    missing = [label for label in domain if label not in colors]
    if missing:
        if custom or project_palette:
            scope = "Scope" if custom else "Project"
            warnings.append(f"{scope} palette has too few available colors. The automatic palette fills the remaining labels.")
        scheme = "Nature" if len(domain) <= len(NATURE) else "Paired interpolation"
        candidates = NATURE if scheme == "Nature" else paired_colors(len(domain))
        # Reserve registered and explicit colors before assigning automatic colors.
        used = set(colors.values())
        available = [color for color in dict.fromkeys(candidates) if color not in used] if used else list(candidates)
        if len(available) < len(missing):
            extra = paired_colors(max(32, 2 * len(domain)))
            initial = used.union(available)
            available.extend(color for color in dict.fromkeys(extra) if color not in initial)
        if len(available) < len(missing):
            available.extend(candidates)
        for label, color in zip(missing, available):
            colors[label] = color
            origins[label] = scheme if color in candidates else "Paired interpolation"

    sources = list(dict.fromkeys(origins[label] for label in domain))
    if "legacy" in sources or "legacy protected" in sources:
        sources = list(dict.fromkeys([*entry.get("sources", []), *sources]))
    if len(set(colors.values())) < len(colors):
        warnings.append("Some labels share a color. Check the encoded variable and provide another way to identify these labels.")
    elif "Paired interpolation" in sources and len(domain) > len(NATURE):
        warnings.append(f"The color key has {len(domain)} categories. Check that these are the intended groups and can be identified on the rendered marks.")
    entry["colors"] = {label: colors[label] for label in domain}
    entry["color_sources"] = {label: origins[label] for label in domain}
    entry["sources"] = sources
    if "description" in update:
        entry["description"] = update["description"]


def scale_number(value):
    if type(value) not in (int, float) or not isfinite(value):
        raise ValueError("Continuous scale values must be finite numbers")
    return value


def resolve_continuous(spec):
    """Validate and normalize a portable continuous scale, retaining legacy specs."""
    if "stops" not in spec:
        return spec
    stops = spec["stops"]
    if not isinstance(stops, list) or len(stops) < 2:
        raise ValueError("A continuous scale requires at least two stops")
    if any(not isinstance(stop, dict) or not {"value", "color"} <= stop.keys() for stop in stops):
        raise ValueError("Each continuous stop needs a value and a hex color")
    values = [scale_number(stop["value"]) for stop in stops]
    if any(right <= left for left, right in zip(values, values[1:])):
        raise ValueError("Continuous stops must have strictly increasing values")
    limits = spec.get("limits", [values[0], values[-1]])
    if not isinstance(limits, list) or len(limits) != 2 or list(map(scale_number, limits)) != [values[0], values[-1]]:
        raise ValueError("Continuous limits must equal the first and last stop values")
    transform = spec.get("transform", "linear")
    if transform not in ("linear", "log10") or (transform == "log10" and limits[0] <= 0):
        raise ValueError("Use a linear transform or log10 with positive limits")
    if "center" in spec and scale_number(spec["center"]) not in values[1:-1]:
        raise ValueError("The center must match an interior stop value")
    if "breaks" in spec:
        breaks = spec["breaks"]
        if not isinstance(breaks, list) or not breaks:
            raise ValueError("Continuous breaks must be a nonempty array")
        breaks = list(map(scale_number, breaks))
        if not limits[0] <= breaks[0] <= breaks[-1] <= limits[1] or any(
            b <= a for a, b in zip(breaks, breaks[1:])
        ):
            raise ValueError("Continuous breaks must increase within the limits")
    return {
        **spec,
        "stops": [{"value": value, "color": hex_color(stop["color"])} for value, stop in zip(values, stops)],
        "limits": limits,
        "transform": transform,
        "na_color": hex_color(spec.get("na_color", "#E6E6E6")),
    }


@contextmanager
def project_lock(directory):
    """Serialize read-modify-write so parallel runs preserve each other's choices."""
    with (directory / ".lock").open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def write_json(path, data):
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def update_project(project, request=None):
    """Initialize or merge a partial update at the plotting project's root."""
    project = Path(project).absolute()
    if request is None:
        request = {}
    if not project.is_dir():
        raise ValueError(f"Project path is not a directory: {project}")
    if not isinstance(request, dict) or set(request) - {"style", "categorical_default", "categorical", "continuous"}:
        raise ValueError("Expected a style update with style, categorical_default, categorical, or continuous keys")

    directory = project / ".plotskill"
    directory.mkdir(exist_ok=True)
    path = directory / "style.json"
    warnings = []
    with project_lock(directory):
        if path.exists():
            state = json.loads(path.read_text(encoding="utf-8"))
            if not request and state["style"] == resolve_style(state["style"]):
                return {"path": str(path), "warnings": warnings, "state": state}
        else:
            state = {"theme": "cnsplots-0.5.0", "style": {}, "categorical": {}, "continuous": {}}
        state["style"] = resolve_style({**state["style"], **request.get("style", {})})
        if "categorical_default" in request:
            palette = request["categorical_default"]
            if palette is None:
                state.pop("categorical_default", None)
            else:
                if not isinstance(palette, dict) or not isinstance(palette.get("colors"), list) or not palette["colors"]:
                    raise ValueError("categorical_default needs a nonempty colors array, or null to clear it")
                state["categorical_default"] = {
                    "name": palette.get("name", "user"),
                    "colors": [hex_color(color) for color in palette["colors"]],
                }
        for name, update in request.get("categorical", {}).items():
            scope_warnings = []
            update_categories(state["categorical"].setdefault(name, {}), update, scope_warnings, state.get("categorical_default"))
            warnings.extend(f"{name}: {warning}" for warning in scope_warnings)
        for name, update in request.get("continuous", {}).items():
            state["continuous"][name] = resolve_continuous({**state["continuous"].get(name, {}), **update})
        write_json(path, state)
    return {"path": str(path), "warnings": warnings, "state": state}


def read_update(source):
    if source is None:
        return {}
    if source == "-":
        raw = sys.stdin.read()
    else:
        try:
            raw = Path(source).read_text(encoding="utf-8-sig")
        except OSError:
            if not source.lstrip().startswith("{"):
                raise
            raw = source
    return json.loads(raw.lstrip("\ufeff"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="Working project root")
    parser.add_argument("--update", help="Style update as a JSON file, JSON object, or - for stdin")
    args = parser.parse_args()
    try:
        result = update_project(args.project, read_update(args.update))
    except (OSError, ValueError, TypeError, AttributeError) as error:
        parser.exit(1, f"nature-plot-studio: {error}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
