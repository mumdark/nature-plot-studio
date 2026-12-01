"""Compare required identifiers, coordinates and colors with a finished view."""

import argparse
import json
from math import isfinite
import sys

from project_style import hex_color


def check_required_ids(required, observed):
    """Check that every required identifier is represented in the observed layer."""
    required = dict.fromkeys(required)
    if not required:
        raise ValueError("No required identifiers supplied")
    observed = set(observed)
    missing_count = 0
    examples = []
    for identifier in required:
        if identifier not in observed:
            missing_count += 1
            if len(examples) < 5:
                examples.append(repr(identifier))
    if missing_count:
        raise ValueError(
            f"{missing_count} of {len(required)} required identifiers missing, "
            f"including {', '.join(examples)}"
        )


def check_visible_range(positions, limits):
    """Check (identifier, numeric position) pairs against inclusive view limits."""
    low, high = sorted(limits)
    if not (isfinite(low) and isfinite(high)):
        raise ValueError(f"Expected finite view limits, got {limits!r}")
    total = outside = 0
    examples = []
    for identifier, position in positions:
        total += 1
        try:
            in_view = isfinite(position) and low <= position <= high
        except TypeError as error:
            raise ValueError(f"Expected a numeric position for {identifier!r}, got {position!r}") from error
        if not in_view:
            outside += 1
            if len(examples) < 5:
                examples.append(f"{identifier!r}={position!r}")
    if not total:
        raise ValueError("No required coordinates supplied")
    if outside:
        raise ValueError(
            f"{outside} of {total} required coordinates outside [{low}, {high}] "
            f"or non-finite, including {', '.join(examples)}"
        )


def check_category_colors(labels, applied, registered, *, overrides=None):
    """Check each required category's bound base color, including explicit alpha."""
    expected = dict(registered)
    if overrides:
        expected.update(overrides)
    labels = dict.fromkeys(labels)
    if not labels:
        raise ValueError("No required category labels supplied")
    for label in labels:
        if label not in expected:
            raise ValueError(f"No registered or explicitly overridden color for {label!r}")
        if label not in applied:
            raise ValueError(f"No applied color for {label!r}")
        actual = hex_color(applied[label]).ljust(9, "F")
        wanted = hex_color(expected[label]).ljust(9, "F")
        if actual != wanted:
            raise ValueError(f"Color for {label!r} is {actual}, expected {wanted}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    checks = {
        "coverage": check_required_ids,
        "range": check_visible_range,
        "colors": check_category_colors,
    }
    parser.add_argument("check", choices=checks, help="Read named function arguments as JSON on stdin")
    args = parser.parse_args()
    try:
        checks[args.check](**json.load(sys.stdin))
    except (TypeError, ValueError) as error:
        parser.exit(1, f"{args.check}: {error}\n")


if __name__ == "__main__":
    main()
