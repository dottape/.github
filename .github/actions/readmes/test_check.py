import json
import unittest
from tempfile import TemporaryDirectory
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

    def test_current_draft_matches_both_manifest_profiles(self):
        text = "v0.1 archive. v0.2 working draft: portable-alpha1 and portable-alpha2."
        profiles = ["portable-alpha1", "portable-alpha2"]
        with TemporaryDirectory() as tmp, patch("check.ROOT", Path(tmp)):
            for version in ("v0.1", "v0.2"):
                folder = Path(tmp, "spec", version)
                folder.mkdir(parents=True)
                (folder / "index.md").touch()
            schema = folder / "manifest.schema.json"
            schema.write_text(json.dumps({"properties": {"profile": {"enum": profiles}}}))
            for doc in (Path("README.md"), Path("apps/studio/README.md")):
                check_versions(doc, text)
                for bad in (text.replace("portable-alpha2", ""), text + " portable-alpha3",
                            text.replace("working draft", "stable")):
                    with self.assertRaises(ValueError):
                        check_versions(doc, bad)
            schema.write_text(json.dumps({"properties": {"profile": {"enum": profiles[:1]}}}))
            with self.assertRaisesRegex(ValueError, "manifest profile"):
                check_versions(Path("README.md"), text)

    def test_community_host_is_exact_and_https_only(self):
        urls = set()
        link = "https://community.dottape.dev/?board=rfc"
        check_link(Path("README.md"), link, set(), urls)
        self.assertEqual(urls, {link})
        for bad in ("http://community.dottape.dev/", "https://community.dottape.dev.example/"):
            with self.assertRaises(ValueError):
                check_link(Path("README.md"), bad, set(), urls)

    def test_api_host_is_exact_and_https_only(self):
        urls = set()
        for bad in ("http://api.dottape.dev/", "https://api.dottape.dev.example/",
                    "https://other.api.dottape.dev/", "https://api.dottape.dev:8443/",
                    "https://api.dottape.dev@unreviewed.example/", "https://api.dottape.dev/demo.tape"):
            with self.subTest(link=bad), self.assertRaises(ValueError):
                check_link(Path("README.md"), bad, set(), urls)
        link = "https://api.dottape.dev/api/registry/v1/catalog"
        check_link(Path("README.md"), link, set(), urls)
        self.assertEqual(urls, {link})

    def test_reader_archive_matches_latest_documented_profile(self):
        with TemporaryDirectory() as tmp, patch("check.ROOT", Path(tmp)):
            readers = Path(tmp, "tools/format")
            readers.mkdir(parents=True)
            (readers / "prepare.mjs").touch()
            (readers / "dottape-v0.1-test.tar.gz").touch()
            (readers / "dottape-portable-alpha1.tar.gz").touch()
            text = "v0.1 and experimental v0.2 portable-alpha1"
            check_versions(Path("README.md"), text)
            with self.assertRaisesRegex(ValueError, "missing pinned reader for portable-alpha2"):
                check_versions(Path("README.md"), text + " and portable-alpha2")
            (readers / "dottape-portable-alpha2.tar.gz").touch()
            check_versions(Path("README.md"), text + " and portable-alpha2")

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
