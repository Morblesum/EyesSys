import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import BadZipFile, ZipFile

from app.static_assets import extract_assets


class StaticAssetsTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.archive = self.root / "assets.zip"
        tmp = patch.object(tempfile, "tempdir", root.name)
        tmp.start()
        self.addCleanup(tmp.stop)

    def test_partial_cache_and_concurrent_instances(self):
        old = self.root / "streamlit_static"
        old.mkdir()
        marker = old / "keep"
        marker.write_bytes(b"untouched")
        with ZipFile(self.archive, "w") as z:
            z.writestr("index.html", b"new")
            z.writestr("js/main.js", b"js")
        with extract_assets(self.archive) as first:
            with extract_assets(self.archive) as second:
                self.assertNotEqual(first, second)
                self.assertEqual((Path(second) / "index.html").read_bytes(), b"new")
            self.assertEqual((Path(first) / "js/main.js").read_bytes(), b"js")
        self.assertEqual(marker.read_bytes(), b"untouched")
        self.assertFalse(Path(first).exists())
        self.assertFalse(Path(second).exists())

    def test_invalid_archive_leaves_no_partial_directory(self):
        self.archive.write_bytes(b"broken")
        with self.assertRaises(BadZipFile):
            extract_assets(self.archive)
        self.assertEqual(list(self.root.iterdir()), [self.archive])

    def test_missing_or_empty_index(self):
        for entry in ("other", "index.html"):
            with ZipFile(self.archive, "w") as z:
                z.writestr(entry, b"")
            with self.assertRaises(ValueError):
                extract_assets(self.archive)
            self.assertEqual(list(self.root.iterdir()), [self.archive])
