"""Color precedence and persistence for figures with an existing design."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).absolute().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from project_style import NATURE, paired_colors, update_project


class InheritedColorTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / ".plotskill" / "style.json"

    def apply(self, **groups):
        return update_project(self.root, {"groups": groups})["state"]

    def test_new_project_and_cross_mode_lock(self):
        original = {"A": "#665544", "B": "#456789"}
        first = self.apply(labels=["B", "A"], code_colors={**original, "absent": "#999999"})
        self.assertEqual(first["groups"], original)
        self.assertEqual(first["group_sources"]["B"], "original code")
        next_run = self.apply(labels=["C", "A"], reference_colors={"A": "#123456", "C": "#AA00BB"})
        self.assertEqual(next_run["groups"], {**original, "C": "#AA00BB"})
        self.assertEqual(next_run["group_sources"]["C"], "reference figure")
        self.assertEqual(self.apply(labels=["C", "B"], data_colors={"B": "#AAFF11"}), next_run)

    def test_project_palette_precedence_is_opt_in(self):
        update_project(self.root, {"categorical_default": {"colors": ["#A0B0C0"]}})
        self.assertEqual(self.apply(labels=["A"], data_colors={"A": "#654321"})["groups"]["A"], "#654321")
        for field in ("code_colors", "reference_colors"):
            with self.subTest(field=field):
                labels = [field + str(i) for i in range(4)]
                inherited = {k: "#010203" for k in labels[:2]}
                data = {k: "#010101" for k in labels[:3]}
                state = self.apply(labels=labels, data_colors=data, **{field: inherited})
                self.assertEqual([state["groups"][k] for k in labels],
                                 ["#A0B0C0", "#010203", "#010101", NATURE[0]])
                self.assertEqual(state["groups"]["A"], "#654321")

    def test_explicit_user_change_and_automatic_lock(self):
        self.apply(labels=["A", "B"])
        state = self.apply(labels=["A", "B"], colors={"A": "#110033"},
                           reference_colors={"A": "#111111", "B": "#222222"})
        self.assertEqual(state["groups"], {"A": "#110033", "B": NATURE[1]})
        self.assertEqual(state["group_sources"], {"A": "user assignments", "B": "Nature"})

    def test_empty_inherited_map_and_domain_growth(self):
        labels = [str(n) for n in range(12)]
        state = self.apply(labels=labels, reference_colors={}, data_colors={"outside": "#010101"})
        self.assertEqual(state["groups"], dict(zip(labels, paired_colors(12))))
        subset = self.apply(labels=labels[::2], code_colors={k: "#111111" for k in labels})
        self.assertEqual(state, subset)

    def test_only_used_metadata_can_affect_inherited_groups(self):
        state = self.apply(labels=["A", "B"], code_colors={"A": "#0000ff", "other": None},
                           data_colors={"A": None, "B": "#999999", "other": "unknown"})
        self.assertEqual(state["groups"], {"A": "#0000FF", "B": "#999999"})
        with self.assertRaisesRegex(ValueError, "Expected a hex color"):
            self.apply(labels=["C"], code_colors={}, data_colors={"C": "invalid"})

    def test_preview_and_failed_requests_do_not_recolor(self):
        first = self.apply(labels=["A"])
        before = self.path.read_bytes()
        request = {"groups": {"labels": ["A", "B"], "code_colors": {"B": "#010101"}}}
        draft = update_project(self.root, request, preview=True)["state"]
        self.assertEqual(draft["groups"]["B"], "#010101")
        self.assertEqual(self.path.read_bytes(), before)
        for bad in ({"code_colors": {}, "reference_colors": {}}, {"code_colors": []},
                    {"reference_colors": {"B": "blue"}}, {"code_colors": {}, "colors": {"C": "#101010"}}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.apply(labels=["B"], **bad)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(update_project(self.root)["state"], first)
        self.assertEqual(update_project(self.root, request)["state"], draft)

    def test_resolve_again_if_another_writer_saved_a_color(self):
        request = {"groups": {"labels": ["A"], "reference_colors": {"A": "#111111"}}}
        draft = update_project(self.root, request, preview=True)["state"]
        self.assertFalse(self.path.exists())
        self.apply(labels=["A"], code_colors={"A": "#222222"})
        saved = update_project(self.root, request)["state"]
        self.assertEqual(draft["groups"]["A"], "#111111")
        self.assertEqual(saved["groups"]["A"], "#222222")

    def test_cli_preserves_project_style_and_continuous_scale(self):
        initial = update_project(self.root, {
            "style": {"body_pt": 11, "font_family": "Arial"},
            "continuous": {"quantity": {"stops": [
                {"value": 0, "color": "#101010"}, {"value": 2, "color": "#999999"}]}},
        })["state"]
        request = {"groups": {"labels": ["组 1"], "reference_colors": {"组 1": "#1122FF"}}}
        command = [sys.executable, "-B", str(SCRIPTS / "project_style.py"), "--project",
                   str(self.root), "--update", "-"]
        for extra in (["--preview"], []):
            result = json.loads(subprocess.check_output(command + extra, input=json.dumps(request).encode()))
            state = result["state"]
            self.assertEqual(state["groups"]["组 1"], "#1122FF")
            self.assertEqual(initial["style"], state["style"])
            self.assertEqual(initial["continuous"], state["continuous"])
            self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), initial if extra else state)


if __name__ == "__main__":
    unittest.main()
