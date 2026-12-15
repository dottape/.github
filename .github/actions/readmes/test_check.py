import unittest
from pathlib import Path
from unittest.mock import patch

from check import check_versions, check_link, probe


class ReadmeTests(unittest.TestCase):
    def test_version_drift(self):
        profile = Path("profile/README.md")
        text = "v0.1 and experimental v0.2 portable-alpha1"
        check_versions(profile, text)
        for old, new in [("experimental", "stable"), ("portable-alpha1", "portable-alpha2"),
                         ("v0.1", "v0.3")]:
            with self.assertRaises(ValueError):
                check_versions(profile, text.replace(old, new))

    def test_links_and_anchors(self):
        profile = Path("profile/README.md")
        tracked = {profile, Path("profile/side-lengths.svg")}
        check_link(profile, "side-lengths.svg", tracked, set())
        check_link(profile, "#how-a-tape-travels", tracked, set())
        for bad in ["missing.md", "#no-such-section", "../../outside", "https://unstream.app/demo.tape"]:
            with self.assertRaises(ValueError):
                check_link(profile, bad, tracked, set())

    @patch("check.subprocess.run")
    def test_broken_target_and_redirect_boundary(self, run):
        run.return_value.returncode = 22
        run.return_value.stdout = "404 "
        self.assertIn("404", probe("https://dottape.dev/"))
        run.return_value.stdout = "302 https://unreviewed.example/"
        self.assertIn("302", probe("https://dottape.dev/"))
        self.assertEqual(run.call_count, 2)
