"""Compare required coordinates and categorical colors with a finished view."""

import argparse
import json
from math import isfinite
import sys

from project_style import hex_color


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
    parser.add_argument("check", choices=("range", "colors"), help="Read named function arguments as JSON on stdin")
    args = parser.parse_args()
    check = check_visible_range if args.check == "range" else check_category_colors
    try:
        check(**json.load(sys.stdin))
    except (TypeError, ValueError) as error:
        parser.exit(1, f"{args.check}: {error}\n")


if __name__ == "__main__":
    main()
