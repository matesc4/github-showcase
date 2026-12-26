"""Funktionsprüfungen mit synthetischen Testbildern."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, UnidentifiedImageError

import photo


HERE = Path(__file__).parent


class PhotoTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "sample.png"
        self.target = Path(directory.name) / "result.jpg"
        Image.new("RGB", (100, 60), "white").save(self.source)

    def test_example_cli(self):
        subprocess.run(
            [sys.executable, "-B", str(HERE / "photo.py"),
             str(HERE / "examples/eingabe.png"), str(self.target),
             "--kante", "720", "--abdecken", "573", "375", "234", "52"],
            check=True, capture_output=True,
        )
        with Image.open(self.target) as output:
            self.assertEqual(output.format, "JPEG")
            self.assertEqual(output.size, (720, 450))
            self.assertLess(max(output.getpixel((520, 300))), 6)
            self.assertGreater(min(output.getpixel((520, 348))), 180)

    def test_rotation_precedes_mask_and_source_metadata_does_not_transfer(self):
        source = self.source.with_suffix(".jpg")
        exif = Image.Exif()
        exif[274] = 6  # Drehung um 90 Grad im Uhrzeigersinn
        exif[315] = "TEST_ARTIST"
        exif[34853] = {1: "N", 3: "E"}  # synthetische GPS-Referenzfelder
        Image.new("RGB", (100, 60), "white").save(
            source, exif=exif, comment=b"TEST_NOTE", icc_profile=b"TEST_PROFILE"
        )
        with Image.open(source) as original:
            self.assertIn(34853, original.getexif())
        photo.prepare(source, self.target, cover=(10, 70, 40, 20))
        with Image.open(self.target) as output:
            self.assertEqual(output.size, (60, 100))
            self.assertLess(max(output.getpixel((30, 80))), 6)
            self.assertFalse(output.getexif())
            self.assertNotIn("comment", output.info)
            self.assertNotIn("icc_profile", output.info)
        self.assertNotIn(b"TEST_", self.target.read_bytes())

    def test_hidden_pixels_do_not_affect_resampling(self):
        # Zwei Bilder unterscheiden sich nur innerhalb des verdeckten Felds.
        results = []
        sources = []
        for color in ("red", "blue"):
            pixels = Image.new("RGB", (100, 60), "white")
            pixels.paste(color, (12, 8, 39, 29))
            pixels.save(self.source)
            sources.append(self.source.read_bytes())
            output = self.target.with_name(color + ".jpg")
            photo.prepare(self.source, output, edge=43, cover=(12, 8, 27, 21))
            with Image.open(output) as image:
                self.assertEqual(image.size, (43, 26))
            results.append(output.read_bytes())
        self.assertNotEqual(*sources)
        self.assertEqual(*results)

    def test_transparency_becomes_white_without_upscaling(self):
        Image.new("RGBA", (30, 20), (35, 40, 45, 0)).save(self.source)
        photo.prepare(self.source, self.target)
        with Image.open(self.target) as output:
            self.assertEqual(output.size, (30, 20))
            self.assertEqual(output.getpixel((10, 10)), (255, 255, 255))

    def test_invalid_rectangles_leave_no_output(self):
        for box in [(-1, 0, 5, 5), (0, 0, 0, 5), (97, 0, 4, 5), (0, 59, 2, 2)]:
            with self.subTest(box=box), self.assertRaises(ValueError):
                photo.prepare(self.source, self.target, cover=box)
        self.assertFalse(self.target.exists())

    def test_size_limits(self):
        for limit in ("MAX_BYTES", "MAX_PIXELS"):
            with patch.object(photo, limit, 10), self.assertRaises(ValueError):
                photo.prepare(self.source, self.target)
        for edge in (0, 4097):
            with self.assertRaises(ValueError):
                photo.prepare(self.source, self.target, edge=edge)
        self.assertFalse(self.target.exists())

    def test_invalid_file(self):
        self.source.write_bytes(b"not an image")
        with self.assertRaises(UnidentifiedImageError):
            photo.prepare(self.source, self.target)
        self.assertFalse(self.target.exists())

    def test_tiff_is_not_an_allowed_input(self):
        # Ordinary synthetic RGB TIFF, not a vulnerability exploit.
        tiff = self.source.with_suffix(".tiff")
        Image.new("RGB", (12, 12), "white").save(tiff)
        with self.assertRaises(UnidentifiedImageError):
            photo.prepare(tiff, self.target)
        self.assertFalse(self.target.exists())

    def test_tiff_content_rejected_despite_allowed_extension(self):
        for suffix in (".jpg", ".jpeg", ".png"):
            with self.subTest(suffix=suffix):
                source = self.source.with_name("sample-tiff" + suffix)
                Image.new("RGB", (12, 12), "white").save(source, format="TIFF")
                with self.assertRaises(UnidentifiedImageError):
                    photo.prepare(source, self.target)
                self.assertFalse(self.target.exists())

    def test_animation_rejected(self):
        Image.new("RGB", (10, 10), "red").save(
            self.source, save_all=True, append_images=[Image.new("RGB", (10, 10), "blue")]
        )
        with self.assertRaisesRegex(ValueError, "Einzelbilder"):
            photo.prepare(self.source, self.target)
        self.assertFalse(self.target.exists())

    def test_existing_file_survives(self):
        photo.prepare(self.source, self.target)
        before = self.target.read_bytes()
        with self.assertRaises(FileExistsError):
            photo.prepare(self.target, self.target, edge=30)
        self.assertEqual(before, self.target.read_bytes())


    def cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(HERE / "photo.py"), *map(str, args)],
            capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )

    def test_examples_are_equivalent_in_both_languages(self):
        sample = HERE / "examples/eingabe.png"
        before = sample.read_bytes()
        other = self.target.with_name("de.jpg")
        en = self.cli("--lang", "en", sample, self.target, "--edge", 720,
                      "--cover", 573, 375, 234, 52)
        de = self.cli(sample, other, "--kante", 720, "--abdecken", 573, 375, 234, 52)
        self.assertEqual((en.returncode, de.returncode), (0, 0))
        self.assertIn("JPEG saved", en.stdout)
        self.assertIn("JPEG gespeichert", de.stdout)
        self.assertEqual(self.target.read_bytes(), other.read_bytes())
        self.assertEqual(sample.read_bytes(), before)

    def test_localized_help(self):
        for lang, words in (("en", ("INPUT", "WIDTH", "Longest edge")),
                            ("de", ("EINGABE", "BREITE", "Längste Seite"))):
            run = self.cli("--help", "--lang", lang)
            self.assertEqual(run.returncode, 0)
            for word in words:
                self.assertIn(word, run.stdout)

    def test_localized_invalid_cover(self):
        for lang, word in (("de", "Rechteck"), ("en", "rectangle")):
            run = self.cli(self.source, self.target, "--lang", lang,
                           "--cover", 99, 0, 3, 10)
            self.assertEqual(run.returncode, 2)
            self.assertIn(word, run.stderr)
            self.assertTrue(run.stderr.endswith("\n"))
            self.assertFalse(run.stderr.endswith("\\n"))
            self.assertFalse(self.target.exists())

    def test_english_overwrite_guard(self):
        self.target.write_bytes(b"keep")
        run = self.cli(self.source, self.target, "--lang=en")
        self.assertEqual(run.returncode, 2)
        self.assertIn("already exists", run.stderr)
        self.assertEqual(self.target.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
