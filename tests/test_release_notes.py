from __future__ import annotations

import unittest

from scripts.render_release_notes import render


class ReleaseNotesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = {
            "release_tag": "v0.3.3",
            "version": "0.3.3",
            "repository": "anime-db-project/anime-db-bot",
            "source_commit": "a" * 40,
            "checksums": {"name": "SHA256SUMS.txt"},
            "artifacts": [
                {
                    "platform": p,
                    "architecture": a,
                    "name": f"anime-db-bot-v0.3.3-{p}-{a}.zip",
                    "size": 2097152,
                }
                for p, a in (
                    ("windows", "x64"),
                    ("linux", "x64"),
                    ("linux", "arm64"),
                    ("macos", "x64"),
                    ("macos", "arm64"),
                )
            ],
        }

    def test_release_notes_include_complete_download_table(self) -> None:
        text = render(self.manifest)
        self.assertIn("## Download", text)
        self.assertIn("## Getting started", text)
        self.assertIn("## Included functionality", text)
        self.assertIn("OpenAPI 3.1", text)
        self.assertIn("SHA256SUMS.txt", text)
        self.assertIn("2.0 MiB", text)
        self.assertIn("not expiring", text.lower())
        self.assertEqual(text.count("<details>"), 3)
        self.assertEqual(text.count("<details>"), text.count("</details>"))
        self.assertNotIn("<details open", text)
        self.assertNotIn("Build duration", text)

    def test_missing_platform_raises(self) -> None:
        self.manifest["artifacts"].pop()
        with self.assertRaises(AssertionError):
            render(self.manifest)


if __name__ == "__main__":
    unittest.main()
