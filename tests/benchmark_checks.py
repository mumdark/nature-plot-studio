"""Measure new in-memory checks and paired exports; run manually, not on each plot."""

import json
from pathlib import Path
import platform
import random
import statistics
import sys
import tempfile
from time import perf_counter

sys.path.insert(0, str(Path(__file__).absolute().parents[1] / "scripts"))
from check_encoding import check_aligned_positions, check_connections, check_disjoint_intervals


def fixture(count):
    reference = [(i, i / count) for i in range(count)]
    observed = list(reversed(reference))
    expected = [(i, i, i + 1) for i in range(count)]
    actual = list(reversed(expected))
    intervals = [(0, i, i / count, (i + 1) / count) for i in range(count)]
    random.Random(42).shuffle(intervals)
    return {
        "alignment": lambda: check_aligned_positions(reference, observed, tolerance=1e-10, units="normalized position"),
        "connections": lambda: check_connections(expected, actual),
        "intervals": lambda: check_disjoint_intervals(intervals, tolerance=1e-10, units="normalized position"),
    }


def median_ms(function, repeats=7):
    function()
    samples = []
    for _ in range(repeats):
        start = perf_counter()
        function()
        samples.append((perf_counter() - start) * 1000)
    return statistics.median(samples)


def memory_benchmark():
    results = {}
    for count in (10000, 100000):
        checks = fixture(count)
        row = {name: round(median_ms(check), 3) for name, check in checks.items()}
        row["combined_ms"] = round(median_ms(lambda: [check() for check in checks.values()]), 3)
        results[count] = row
    results[10000]["within_100_ms_target"] = results[10000]["combined_ms"] <= 100
    return results


def export_benchmark(count=10000, repeats=5):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    import numpy as np
    from text_layout import save_figure
    from theme_matplotlib import project_theme

    # Minimal primitives with shared positions, connections and separate spans.
    x = np.linspace(0, 1, count + 1)
    segments = np.empty((count, 2, 2))
    segments[:, 0, 0], segments[:, 1, 0] = x[:-1], x[1:]
    segments[:, :, 1] = .5
    reference = list(enumerate(x[:-1]))
    expected = [(i, i, i + 1) for i in range(count)]
    endpoint_ids = list(range(count + 1))

    def verify():
        # Include bulk extraction from the array supplied to the renderer.
        observed = list(enumerate(segments[:, 0, 0]))
        actual = [(i, endpoint_ids[i], endpoint_ids[i + 1]) for i in range(count)]
        intervals = [(0, i, row[0, 0], row[1, 0]) for i, row in enumerate(segments)]
        check_aligned_positions(reference, observed, tolerance=1e-10, units="normalized position")
        check_connections(expected, actual)
        check_disjoint_intervals(intervals, tolerance=1e-10, units="normalized position")

    with tempfile.TemporaryDirectory() as folder, project_theme(folder):
        fig, ax = plt.subplots(figsize=(180 / 25.4, 90 / 25.4))
        ax.add_collection(LineCollection(segments, linewidths=.5, colors="black"))
        ax.set(xlim=(-.05, 1.05), ylim=(-.05, 1.05), xlabel="Position", ylabel="Value")
        fig.suptitle("Resolved positions", x=.5, ha="center")
        draw_calls = []
        fig.canvas.mpl_connect("draw_event", lambda event: draw_calls.append(1))
        path = Path(folder) / "export.pdf"
        try:
            save_figure(fig, path)
            verify()
            baseline, checked, draws = [], [], []
            for pair in range(repeats):
                for enabled in ((False, True) if pair % 2 == 0 else (True, False)):
                    before = len(draw_calls)
                    start = perf_counter()
                    if enabled:
                        verify()
                    save_figure(fig, path)
                    (checked if enabled else baseline).append((perf_counter() - start) * 1000)
                    draws.append(len(draw_calls) - before)
            return {"records": count, "paired_runs": repeats,
                    "baseline_export_ms": round(statistics.median(baseline), 3),
                    "with_checks_export_ms": round(statistics.median(checked), 3),
                    "median_paired_overhead_ms": round(statistics.median([b - a for a, b in zip(baseline, checked)]), 3),
                    "extraction_and_checks_ms": round(median_ms(verify), 3),
                    "draws_per_export": sorted(set(draws))}
        finally:
            plt.close(fig)


if __name__ == "__main__":
    print(json.dumps({"python": platform.python_version(), "system": platform.platform(),
                      "memory": memory_benchmark(), "export": export_benchmark()}, indent=2))
