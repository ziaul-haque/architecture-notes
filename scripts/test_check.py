import tempfile
import unittest
from pathlib import Path

from check import ADR_SECTIONS, check

GOOD_ADR = "# ADR\n" + "\n".join(ADR_SECTIONS) + "\n"


class CheckTest(unittest.TestCase):
    def run_check(self, files, terms=(), publish=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, text in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return check(root, [root / n for n in files], terms, publish)

    def test_clean_repo_passes(self):
        files = {"README.md": "[one](adr/0001-a.md)", "adr/0001-a.md": GOOD_ADR}
        self.assertEqual(self.run_check(files), [])

    def test_broken_link(self):
        self.assertIn("broken link nope.md", self.run_check({"README.md": "[x](nope.md)"})[0])

    def test_adr_gap_missing_section_and_unindexed(self):
        found = "\n".join(self.run_check({"README.md": "", "adr/0002-a.md": "# ADR"}))
        for expected in ("expected number 0001", "missing '## Context'", "not linked"):
            self.assertIn(expected, found)

    def test_private_values(self):
        # Built at runtime so this file does not trip the checker itself.
        for value in ("10.1" + ".2.3", "someone" + "@example.com", "AKIA" + "A" * 16,
                      "ghp_" + "a" * 36, "-----BEGIN " + "PRIVATE KEY-----"):
            self.assertEqual(len(self.run_check({"a.yml": value})), 1, value)

    def test_private_term_ignores_case_and_is_not_echoed(self):
        self.assertEqual(self.run_check({"a.md": "the ACME way"}, ["Acme"]), ["a.md:1: private term"])

    def test_unfilled_section_only_blocks_publishing(self):
        files = {"a.md": "TODO" + "(author): story"}
        self.assertEqual(self.run_check(files), [])
        self.assertEqual(len(self.run_check(files, publish=True)), 1)


if __name__ == "__main__":
    unittest.main()
