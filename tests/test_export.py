"""Regression checks for theme, fixed text size and safe publication."""

from pathlib import Path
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
            large = [str(i) for i in range(12)]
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
