"""Run: python -m unittest discover tests"""
import tempfile, unittest
from pathlib import Path
from organizer.mover import apply_plan, undo_last, scan_files


class MoverTest(unittest.TestCase):
    def test_apply_and_undo(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "a.txt").write_text("hello")
            files = [p.name for p in scan_files(root)]
            self.assertEqual(files, ["a.txt"])
            r = apply_plan(root, [{"src": "a.txt", "category": "Notes", "new_name": "hello_note"}])
            self.assertEqual(r["moved"], 1)
            self.assertTrue((root / "Notes" / "hello_note.txt").exists())
            undo_last(root)
            self.assertTrue((root / "a.txt").exists())
            self.assertFalse((root / "Notes").exists())

    def test_blocks_escape(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "r"; root.mkdir()
            (root / "a.txt").write_text("x")
            r = apply_plan(root, [{"src": "a.txt", "category": "../../evil", "new_name": "x"}])
            self.assertEqual(r["moved"], 0)


if __name__ == "__main__":
    unittest.main()
