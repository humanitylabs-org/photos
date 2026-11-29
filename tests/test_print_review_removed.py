"""Monthly print review (switch print-review, humanitylabs-org/photos#2) was dropped (#26): the switch, the tool, the
page routes, the status field and the saved monthly sets are gone.
Run: python3 -m unittest discover -s tests"""
import os
import pathlib
import unittest

from test_front import load

ROOT = pathlib.Path(__file__).resolve().parent.parent


class PrintReviewRemoved(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load()

    def test_switch_tool_and_code_gone(self):
        m = self.m
        self.assertNotIn("print-review", [x["id"] for x in m.switches_doc()["switches"]])
        names = [t["name"] for t in m.rpc({"method": "tools/list", "id": 1})["result"]["tools"]]
        self.assertNotIn("photos_print_review", names)
        r = m.rpc({"method": "tools/call", "id": 2, "params": {"name": "photos_print_review", "arguments": {}}})
        self.assertIn("error", r)
        for name in ("print_review", "print_review_save", "print_thumb", "PRINT_SWITCH"):
            self.assertFalse(hasattr(m, name), name)

    def test_page_has_no_print_review(self):
        for f in ("web/index.html", "web/app.js", "web/styles.css", "openapi.json"):
            text = (ROOT / f).read_text()
            self.assertNotIn("print-review", text, f)
            self.assertNotIn("open-prints", text, f)

    def test_stored_values_forgotten_at_start(self):
        m = self.m
        m._write_json("print-review.json", {"months": {"2026-10": {"assets": [], "note": "x"}}})
        m._write_json("switches.json", {"print-review": True})
        m._drop_removed_switch_state()
        self.assertFalse(os.path.exists(m._state_path("print-review.json")))
        self.assertEqual(m._read_json("switches.json"), {})
        m._drop_removed_switch_state()  # idempotent


if __name__ == "__main__":
    unittest.main()
