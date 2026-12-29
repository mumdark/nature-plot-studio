"""Regression checks for theme, fixed text size and safe publication."""

from pathlib import Path
import json
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).absolute().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from project_style import NATURE, paired_colors, update_project

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import fitz
except ImportError:
    plt = None

from text_layout import save_figure
from theme_matplotlib import project_theme


class RegistryTests(unittest.TestCase):
    def test_nature_paired_and_saved_user_colors(self):
        with tempfile.TemporaryDirectory() as folder:
            small = [str(i) for i in range(10)]
            large = [f"g{i}" for i in range(12)]
            result = update_project(folder, {"categorical": {
                "small": {"description": "first variable", "labels": small},
                "large": {"description": "second variable", "labels": large},
            }})["state"]["categorical"]
            self.assertEqual([result["small"]["colors"][key] for key in small], list(NATURE))
            self.assertEqual([result["large"]["colors"][key] for key in large], list(paired_colors(12)))
            update_project(folder, {"categorical": {"small": {"colors": {"0": "#123456"}}}})
            saved = update_project(folder)["state"]["categorical"]
            self.assertEqual(saved["small"]["colors"]["0"], "#123456")
            self.assertEqual(saved["large"]["colors"], result["large"]["colors"])


    def test_flat_groups_lock_and_priority(self):
        with tempfile.TemporaryDirectory() as folder:
            def apply(**update):
                return update_project(folder, {"groups": update})["state"]["groups"]
            self.assertEqual(apply(labels=["A", "B"]), {"A": NATURE[0], "B": NATURE[1]})
            self.assertEqual(apply(labels=["B"])["B"], NATURE[1])
            self.assertEqual(apply(labels=["B", "A"], data_colors={"A": "#EEEEEE"})["A"], NATURE[0])
            self.assertEqual(apply(colors={"A": "#FFFFFF"}, color_source="agent assignments")["A"], NATURE[0])
            update_project(folder, {"categorical_default": {"colors": ["#123456", "#654321"]}})
            colors = apply(labels=["A", "C", "D"], data_colors={"C": "#112233"})
            self.assertEqual([colors[k] for k in "ACD"], [NATURE[0], "#112233", "#123456"])
            self.assertEqual(apply(colors={"A": "#ABCDEF"}, data_colors={"A": "#000000"})["A"], "#ABCDEF")
            self.assertEqual(apply(data_colors={"A": "#000000"})["A"], "#ABCDEF")
            self.assertNotIn("categorical", update_project(folder)["state"])

    def test_same_color_conflict_warns_without_recoloring(self):
        with tempfile.TemporaryDirectory() as folder:
            for label in ("A", "B"):
                update_project(folder, {"groups": {"labels": [label]}})
            result = update_project(folder, {"groups": {"labels": ["B", "A"]}})
            self.assertEqual(result["state"]["groups"], dict.fromkeys("AB", NATURE[0]))
            self.assertTrue(any("share a color" in w for w in result["warnings"]))

    def test_legacy_names_share_one_color(self):
        with tempfile.TemporaryDirectory() as folder:
            def old(key, **update):
                return update_project(folder, {"categorical": {key: update}})["state"]
            old("group", labels=["A", "B"])
            state = old("Treatment", labels=["B", "A"], colors={"A": "#000000"}, color_source="source data")
            self.assertEqual(state["categorical"]["Treatment"]["colors"], {"A": NATURE[0], "B": NATURE[1]})
            old("Group", colors={"A": "#112233"})
            state = update_project(folder)["state"]
            for entry in state["categorical"].values():
                self.assertEqual(entry["colors"]["A"], "#112233")

    def test_growth_uses_current_comparison_only(self):
        with tempfile.TemporaryDirectory() as folder:
            def register(labels):
                return update_project(folder, {"groups": {"labels": labels}})["state"]["groups"]
            register(["A", "B"])
            colors = register(list("ABCDEFGHIJK"))
            self.assertEqual([colors[k] for k in "ABC"], [*NATURE[:2], paired_colors(11)[0]])
            self.assertEqual(register(["X", "Y"])["X"], NATURE[0])

    def test_migration_conflict_is_local_and_reversible_before_resolution(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ".plotskill" / "style.json"
            path.parent.mkdir()
            legacy = {"style": {"body_pt": 10}, "continuous": {"x": {"label": "X"}},
                      "categorical": {"one": {"colors": {"A": "#111111", "B": "#333333"}},
                                      "two": {"colors": {"A": "#222222", "B": "#333333"}}}}
            path.write_text(json.dumps(legacy), encoding="utf-8")
            state = update_project(folder)["state"]
            self.assertEqual(state["groups"], {"B": "#333333"})
            self.assertEqual(state["continuous"], legacy["continuous"])
            self.assertEqual(state["style"]["body_pt"], 10)
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "Conflicting legacy"):
                update_project(folder, {"groups": {"labels": ["A"]}})
            self.assertEqual(path.read_bytes(), before)
            update_project(folder, {"groups": {"colors": {"A": "#777777"}}})
            self.assertEqual(update_project(folder)["state"]["groups"]["A"], "#777777")


@unittest.skipIf(plt is None, "Matplotlib and PyMuPDF required for export regression")
class ExportTests(unittest.TestCase):
    def test_one_draw_and_unchanged_black_font_sizes(self):
        with tempfile.TemporaryDirectory() as folder, project_theme(folder):
            fig, ax = plt.subplots(figsize=(180 / 25.4, 90 / 25.4))
            try:
                fig.suptitle("Shared values", x=.5, ha="center")
                ax.plot([0, 1], [0, 1])
                ax.set_xlabel("Position")
                ax.set_ylabel("Value")
                calls = []
                fig.canvas.mpl_connect("draw_event", lambda event: calls.append(event))
                path = Path(folder) / "result.pdf"
                save_figure(fig, path)
                self.assertEqual(len(calls), 1)
                with fitz.open(path) as pdf:
                    self.assertEqual(len(pdf), 1)
                    spans = [span for block in pdf[0].get_text("dict")["blocks"] if "lines" in block
                             for line in block["lines"] for span in line["spans"] if span["text"].strip()]
                    self.assertTrue(all(span["color"] == 0 for span in spans))
                    sizes = {round(span["size"], 1) for span in spans}
                    self.assertTrue({8., 9., 10.}.issubset(sizes), sizes)
            finally:
                plt.close(fig)

    def test_overlap_does_not_replace_existing_file_or_shrink_text(self):
        with tempfile.TemporaryDirectory() as folder, project_theme(folder):
            path = Path(folder) / "existing.pdf"
            original = b"previous deliverable"
            path.write_bytes(original)
            fig = plt.figure(figsize=(4, 3))
            try:
                a = fig.text(.4, .5, "First label", fontsize=8)
                b = fig.text(.4, .5, "Second label", fontsize=8)
                with self.assertRaisesRegex(ValueError, "overlaps"):
                    save_figure(fig, path)
                self.assertEqual(path.read_bytes(), original)
                self.assertEqual([a.get_fontsize(), b.get_fontsize()], [8, 8])
                self.assertFalse(list(Path(folder).glob(".plot-*")))
            finally:
                plt.close(fig)

    def test_gray_text_unwanted_role_and_off_center_title_fail(self):
        with tempfile.TemporaryDirectory() as folder, project_theme(folder):
            for case in ("gray", "footer", "title"):
                with self.subTest(case=case):
                    fig = plt.figure(figsize=(4, 3))
                    try:
                        options = {}
                        if case == "gray":
                            fig.text(.4, .5, "Visible label", color="#777777")
                        elif case == "footer":
                            text = fig.text(.4, .1, "Explanation")
                            options["text_roles"] = {text: "footer"}
                        else:
                            fig.suptitle("Main title", x=.2)
                        with self.assertRaises(ValueError):
                            save_figure(fig, Path(folder) / (case + ".pdf"), **options)
                        self.assertFalse((Path(folder) / (case + ".pdf")).exists())
                    finally:
                        plt.close(fig)

    def test_explicit_color_and_intentional_text_overlap_are_retained(self):
        with tempfile.TemporaryDirectory() as folder, project_theme(folder):
            fig = plt.figure(figsize=(4, 3))
            try:
                first = fig.text(.4, .5, "Group", color="#123456")
                second = fig.text(.4, .5, "Group", color="#123456")
                save_figure(fig, Path(folder) / "intentional.pdf",
                            colored_text=(first, second), ignore_text=(second,))
            finally:
                plt.close(fig)


if __name__ == "__main__":
    unittest.main()
