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


def import_groups(state):
    """Collect unambiguous legacy mappings without choosing between conflicting colors."""
    colors = state.setdefault("groups", {})
    origins = state.setdefault("group_sources", {})
    conflicts = set()
    saved = set(colors)
    for entry in state.get("categorical", {}).values():
        for label, value in entry.get("colors", {}).items():
            if label in saved or label in conflicts:
                continue
            color = hex_color(value)
            if label in colors and colors[label] != color:
                conflicts.add(label)
                colors.pop(label)
                origins.pop(label, None)
            else:
                colors[label] = color
                origins[label] = entry.get("color_sources", {}).get(label, "legacy")
    return conflicts


def assign_groups(state, update, warnings, conflicts, palette=None, *, inherit=None):
    """Lock by group name across the project. Allocate against the current domain only."""
    labels = update.get("labels", [])
    if not isinstance(labels, list) or any(not isinstance(label, str) for label in labels):
        raise ValueError("Group labels must be an array of strings")
    colors, origins = state["groups"], state["group_sources"]
    explicit = {k: hex_color(v) for k, v in update.get("colors", {}).items()}
    source = update.get("color_source", "user assignments")
    if source not in COLOR_SOURCES:
        raise ValueError(f"Unknown explicit color source: {source!r}")
    if inherit is not None:
        if "labels" not in update or not isinstance(update[inherit], dict):
            raise ValueError(f"Supply groups.labels and a groups.{inherit} mapping")
        if source != "user assignments" or explicit.keys() - set(labels):
            raise ValueError("Use groups.colors only for user assignments to the target labels")
        # Original figures may include groups absent from the new comparison.
        domain = list(dict.fromkeys(labels))
        data = update.get("data_colors", {})
        if not isinstance(data, dict):
            raise ValueError("Supply groups.data_colors as a mapping")
    else:
        data = {k: hex_color(v) for k, v in update.get("data_colors", {}).items()}
        domain = list(dict.fromkeys([*labels, *explicit, *data]))
    if any(not isinstance(k, str) or not k.strip() for k in domain):
        raise ValueError("Use nonempty strings for group names")
    if source == "user assignments":
        colors.update(explicit)
        origins.update(dict.fromkeys(explicit, source))
        conflicts.difference_update(explicit)
    elif source == "source data":
        data.update(explicit)
    unresolved = conflicts.intersection(domain)
    if unresolved:
        raise ValueError("Conflicting legacy colors. Specify groups.colors for: " +
                         ", ".join(sorted(unresolved)[:5]))

    def fill(candidates, origin):
        used = {colors[k] for k in domain if k in colors}
        available = (c for c in dict.fromkeys(candidates) if c not in used)
        for key in domain:
            if key not in colors:
                color = next(available, None)
                if color is None:
                    break
                colors[key], origins[key] = color, origin

    if inherit is not None:
        # Reuse and Reproduce give the project palette first choice for new groups.
        if state.get("categorical_default"):
            fill(state["categorical_default"]["colors"], "project palette")
        inherited = update[inherit]
        origin = "original code" if inherit == "code_colors" else "reference figure"
        for key in domain:
            if key in colors:
                continue
            if key in inherited:
                colors[key], origins[key] = hex_color(inherited[key]), origin
            elif key in data:
                colors[key], origins[key] = hex_color(data[key]), "source data"
    else:
        for label, value in data.items():
            if label not in colors:
                colors[label], origins[label] = value, "source data"
            elif colors[label] != value:
                warnings.append(f"Kept saved or user color for {label} over source data.")

    if palette:
        fill(palette, "user palette")
    if inherit is None and state.get("categorical_default"):
        fill(state["categorical_default"]["colors"], "project palette")
    if source == "agent assignments":
        for key, value in explicit.items():
            if key not in colors:
                colors[key], origins[key] = value, source
    if any(k not in colors for k in domain):
        if palette or state.get("categorical_default"):
            warnings.append("Palette exhausted. Automatic colors fill the remaining groups.")
        if len(domain) <= len(NATURE):
            fill(NATURE, "Nature")
        else:
            fill(paired_colors(len(domain)), "Paired interpolation")
        if any(k not in colors for k in domain):
            fill(paired_colors(max(32, 2 * len(domain))), "Paired interpolation")
        for i, key in enumerate(domain):
            if key not in colors:
                colors[key], origins[key] = PAIRED[i % len(PAIRED)], "Paired interpolation"
    if len({colors[k] for k in domain}) < len(domain):
        warnings.append("Some groups share a color. Keep locked colors and add a distinguishing cue.")
    elif len(domain) > len(NATURE):
        warnings.append(f"Check that the {len(domain)} groups are distinguishable at reading size.")
    return domain


def update_groups(state, request, warnings):
    conflicts = import_groups(state)
    if "groups" in request:
        update = request["groups"]
        allowed = {"labels", "colors", "data_colors", "color_source", "code_colors", "reference_colors"}
        if not isinstance(update, dict) or set(update) - allowed:
            raise ValueError("Use groups.labels, groups.colors or groups.data_colors")
        selected = {"code_colors", "reference_colors"}.intersection(update)
        if len(selected) > 1:
            raise ValueError("Choose either code_colors or reference_colors for one comparison")
        assign_groups(state, update, warnings, conflicts, inherit=next(iter(selected), None))
    # Older callers may still address a variable. Keep these views synchronized.
    for name, update in request.get("categorical", {}).items():
        entry = state.setdefault("categorical", {}).setdefault(name, {})
        if "palette" in update:
            if not isinstance(update["palette"], list) or not update["palette"]:
                raise ValueError("An explicit palette must be a nonempty array of hex colors")
            entry["palette"] = [hex_color(c) for c in update["palette"]]
            entry["palette_name"] = update.get("palette_name", "user")
        if "description" in update:
            entry["description"] = update["description"]
        domain = assign_groups(state, update, warnings, conflicts, entry.get("palette"))
        entry.setdefault("colors", {}).update({k: state["groups"][k] for k in domain})
    for entry in state.get("categorical", {}).values():
        origins = entry.setdefault("color_sources", {})
        for key in entry.get("colors", {}):
            if key in state["groups"]:
                entry["colors"][key] = state["groups"][key]
                origins[key] = state["group_sources"].get(key, "legacy")
        entry["sources"] = list(dict.fromkeys(origins.values()))
    if conflicts:
        warnings.append("Unresolved legacy groups: " + ", ".join(sorted(conflicts)[:5]))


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


def write_json(path, data, previous=None):
    content = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if content == previous:
        return
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def update_project(project, request=None, *, preview=False):
    """Resolve a project update. A preview never writes the style file."""
    project = Path(project).absolute()
    if request is None:
        request = {}
    if not project.is_dir():
        raise ValueError(f"Project path is not a directory: {project}")
    if not isinstance(request, dict) or set(request) - {"style", "groups", "categorical_default", "categorical", "continuous"}:
        raise ValueError("Expected a style update with style, groups, categorical_default, categorical, or continuous keys")

    directory = project / ".plotskill"
    directory.mkdir(exist_ok=True)
    path = directory / "style.json"
    warnings = []
    with project_lock(directory):
        if path.exists():
            previous = path.read_text(encoding="utf-8")
            state = json.loads(previous)
        else:
            previous = None
            state = {"theme": "cnsplots-0.5.0", "style": {}, "continuous": {}}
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
        update_groups(state, request, warnings)
        for name, update in request.get("continuous", {}).items():
            state["continuous"][name] = resolve_continuous({**state["continuous"].get(name, {}), **update})
        if not preview:
            write_json(path, state, previous)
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
    parser.add_argument("--preview", action="store_true", help="Resolve without saving assignments")
    args = parser.parse_args()
    try:
        result = update_project(args.project, read_update(args.update), preview=args.preview)
    except (OSError, ValueError, TypeError, AttributeError) as error:
        parser.exit(1, f"nature-plot-studio: {error}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
