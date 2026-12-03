"""Check resolved figure structure and encodings without rendering."""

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


class _Problems:
    def __init__(self):
        self.count = 0
        self.examples = []

    def add(self, message):
        self.count += 1
        if len(self.examples) < 5:
            self.examples.append(message)

    def raise_if_any(self, description):
        if self.count:
            raise ValueError(f"{description}: {self.count} problem(s), including " + "; ".join(self.examples))


def _finite(value):
    try:
        return not isinstance(value, bool) and isfinite(value)
    except (TypeError, ValueError, OverflowError):
        return False


def _coordinate_options(tolerance, units):
    if not _finite(tolerance) or tolerance < 0:
        raise ValueError("Supply a finite nonnegative tolerance in the stated coordinate units")
    if not isinstance(units, str) or not units.strip():
        raise ValueError("Supply the common coordinate units")


def _index_rows(rows, width, description):
    """Index rows by unique ID without silently discarding repeated identifiers."""
    indexed = {}
    problems = _Problems()
    try:
        rows = iter(rows)
    except TypeError as error:
        raise ValueError(f"{description}: expected rows") from error
    for number, row in enumerate(rows):
        try:
            if isinstance(row, (str, bytes, dict)) or len(row) != width:
                raise ValueError
            identifier = row[0]
            if width == 3:
                hash(row[1])
                hash(row[2])
            if identifier in indexed:
                problems.add(f"duplicate ID {identifier!r}")
            else:
                indexed[identifier] = row[1] if width == 2 else tuple(row[1:])
        except (TypeError, ValueError, IndexError):
            problems.add(f"row {number} needs {width} fields and a hashable ID")
    problems.raise_if_any(description)
    return indexed


def check_aligned_positions(reference, observed, *, tolerance, units):
    """Compare (ID, scalar position) rows in a common coordinate frame by ID.

    Reference IDs define the required shared subset; extra observed IDs are
    allowed. Use occurrence IDs for repeated marks. Check each relevant
    coordinate component separately after applying the actual transforms.
    """
    _coordinate_options(tolerance, units)
    reference = _index_rows(reference, 2, "Reference positions")
    observed = _index_rows(observed, 2, "Observed positions")
    if not reference:
        raise ValueError("No required alignment positions supplied")
    problems = _Problems()
    for identifier, wanted in reference.items():
        if identifier not in observed:
            problems.add(f"missing {identifier!r}")
            continue
        actual = observed[identifier]
        if not (_finite(wanted) and _finite(actual)):
            problems.add(f"{identifier!r} has non-finite or nonnumeric coordinates")
        elif abs(actual - wanted) > tolerance:
            problems.add(f"{identifier!r}: {actual!r} vs {wanted!r} {units}")
    problems.raise_if_any("Alignment")


def check_connections(expected, observed, *, directed=True):
    """Compare (connection ID, source ID, target ID) rows from a scoped layer.

    Distinct connection IDs preserve repeated endpoint pairs, self-connections
    and many-to-one relationships. With directed=False, endpoint order may
    reverse. This checks endpoint identity; use the coordinate checks for
    physical attachment to the resolved endpoint positions or regions.
    """
    if not isinstance(directed, bool):
        raise ValueError("directed must be a boolean")
    expected = _index_rows(expected, 3, "Expected connections")
    observed = _index_rows(observed, 3, "Observed connections")
    if not expected:
        raise ValueError("No required connections supplied")
    problems = _Problems()
    for identifier, wanted in expected.items():
        if identifier not in observed:
            problems.add(f"missing connection {identifier!r}")
            continue
        actual = observed[identifier]
        if actual != wanted and (directed or actual != wanted[::-1]):
            problems.add(f"{identifier!r}: endpoints {actual!r}, expected {wanted!r}")
    for identifier in observed:
        if identifier not in expected:
            problems.add(f"unexpected connection {identifier!r}")
    problems.raise_if_any("Connections")


def check_disjoint_intervals(intervals, *, tolerance, units):
    """Check (region ID, interval ID, start, end) rows for exclusive occupancy.

    Coordinates must be finite and start <= end. Boundary contact and overlap
    no greater than tolerance are allowed. Separate regions do not interact.
    The count is offending intervals, not every intersecting pair. Empty or
    tolerance-sized intervals occupy no conflicting interior.
    """
    _coordinate_options(tolerance, units)
    groups = {}
    problems = _Problems()
    total = 0
    try:
        intervals = iter(intervals)
    except TypeError as error:
        raise ValueError("Expected interval rows") from error
    for number, row in enumerate(intervals):
        total += 1
        try:
            if isinstance(row, (str, bytes, dict)) or len(row) != 4:
                raise ValueError
            region, identifier, start, end = row
            if not (_finite(start) and _finite(end)) or start > end:
                problems.add(f"{identifier!r}: invalid interval [{start!r}, {end!r}]")
                continue
            groups.setdefault(region, []).append((start, end, identifier))
        except (TypeError, ValueError):
            problems.add(f"row {number} needs four fields and a hashable region ID")
    if not total:
        raise ValueError("No exclusive intervals supplied")
    for region, spans in groups.items():
        # Timsort reuses existing order. Keep the furthest endpoint to detect
        # nested overlaps that an adjacent-pair-only comparison would miss.
        spans.sort(key=lambda span: span[0])
        furthest = None
        previous = None
        for start, end, identifier in spans:
            if end - start <= tolerance:
                continue
            if furthest is not None and min(end, furthest) - start > tolerance:
                problems.add(f"{region!r}: {identifier!r} overlaps {previous!r} ({units})")
            if furthest is None or end > furthest:
                furthest, previous = end, identifier
    problems.raise_if_any("Exclusive intervals")


CHECKS = {
    "coverage": check_required_ids,
    "range": check_visible_range,
    "colors": check_category_colors,
    "alignment": check_aligned_positions,
    "connections": check_connections,
    "intervals": check_disjoint_intervals,
}


def check_batch(jobs):
    """Run [{check, args, name?}, ...] in one process, with bounded diagnostics."""
    if not isinstance(jobs, list) or not jobs:
        raise ValueError("Supply a nonempty list of check jobs")
    problems = _Problems()
    for number, job in enumerate(jobs):
        label = f"job {number + 1}"
        try:
            if not isinstance(job, dict) or set(job) - {"check", "args", "name"}:
                raise ValueError("A job has check, args and an optional name")
            name = job.get("name", label)
            if not isinstance(name, str):
                raise ValueError("Job name must be a string")
            label = name
            kind, arguments = job.get("check"), job.get("args")
            if not isinstance(kind, str) or kind not in CHECKS or not isinstance(arguments, dict):
                raise ValueError("Supply a supported check and an args object")
            CHECKS[kind](**arguments)
        except (TypeError, ValueError) as error:
            problems.add(f"{label}: {error}")
    problems.raise_if_any("Failed checks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    checks = {**CHECKS, "batch": check_batch}
    parser.add_argument("check", choices=checks, help="Read named function arguments as JSON on stdin")
    args = parser.parse_args()
    try:
        payload = json.load(sys.stdin)
        if args.check == "batch":
            check_batch(payload)
        else:
            checks[args.check](**payload)
    except (TypeError, ValueError) as error:
        parser.exit(1, f"{args.check}: {error}\n")


if __name__ == "__main__":
    main()
