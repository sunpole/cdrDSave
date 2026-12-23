"""Unit tests for the CorelDRAW-version patching helpers in cdrdsave.py.

These tests do not need CorelDRAW or PowerShell: they cover the ZIP/RIFF
version-marker logic and pre-flight validation with synthetic data.
"""

from __future__ import annotations

import io
import os
import struct
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from pathlib import Path

import cdrdsave as engine  # noqa: E402
import cdrdsave_update as updater  # noqa: E402


def make_root_dat(core_ver: int = 2700, major: int = 27, form: bytes = b"CDRU") -> bytes:
    fver_payload = (
        b"\xff\xff\xff\xff\x08\x00\x00\x00"
        + struct.pack("<H", core_ver)
        + b"\x01\x00\x00\x00"
        + struct.pack("<H", major)
    )
    vrsn_payload = (
        b"\xff\xff\xff\xff\x02\x00\x00\x00"
        + struct.pack("<H", core_ver)
        + b"\x00" * 6
    )
    body = (
        b"RIFF\x00\x00\x00\x00"
        + form
        + b"fver" + struct.pack("<I", len(fver_payload)) + fver_payload
        + b"vrsn" + struct.pack("<I", len(vrsn_payload)) + vrsn_payload
        + b"JUNK" + struct.pack("<I", 4) + b"ABCD"
    )
    return body[:4] + struct.pack("<I", len(body) - 8) + body[8:]


def make_cdr_zip(path: str, core_ver: int = 2700) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("mimetype", "application/x-vnd.corel.zcf.draw.document+zip")
        zf.writestr("content/root.dat", make_root_dat(core_ver, core_ver // 100))
        zf.writestr(
            "META-INF/metadata.xml",
            f"<x><cdr:CoreVersion>{core_ver}</cdr:CoreVersion>"
            "<cdr:AppVersion>2730</cdr:AppVersion></x>",
        )
        zf.writestr("content/data/page1.dat", b"page-data")


class PatchRootDatTests(unittest.TestCase):
    def test_patch_sets_v25_markers_and_preserves_other_bytes(self):
        original = make_root_dat(2700, 27, b"CDRU")
        patched = engine.patch_root_dat(original)

        self.assertEqual(patched[:4], b"RIFF")
        self.assertEqual(patched[8:12], b"CDRR")
        self.assertEqual(len(patched), len(original))
        # fver data starts at offset 20: core version at +8, major at +14.
        self.assertEqual(struct.unpack_from("<H", patched, 20 + 8)[0], 2500)
        self.assertEqual(struct.unpack_from("<H", patched, 20 + 14)[0], 25)
        # vrsn data starts at offset 44: core version at +8.
        self.assertEqual(struct.unpack_from("<H", patched, 44 + 8)[0], 2500)
        # Byte 10 of fver (0x01) and the trailing unknown chunk are preserved.
        self.assertEqual(patched[20 + 10], 1)
        self.assertEqual(patched[-12:], original[-12:])

    def test_patch_rejects_non_riff(self):
        with self.assertRaises(ValueError):
            engine.patch_root_dat(b"not a riff file at all")

    def test_patch_rejects_missing_version_chunks(self):
        broken = b"RIFF" + struct.pack("<I", 12) + b"CDRU" + b"JUNK" + struct.pack("<I", 4) + b"ABCD"
        with self.assertRaises(ValueError):
            engine.patch_root_dat(broken)


class SpoofedCopyTests(unittest.TestCase):
    def test_spoofed_copy_patches_zip_without_touching_source(self):
        with tempfile.TemporaryDirectory(prefix="cdrdsave-test-") as tmp:
            src = os.path.join(tmp, "source.cdr")
            make_cdr_zip(src, 2700)
            with open(src, "rb") as fh:
                before = fh.read()
            events = []

            out, ver, spoofed = engine.make_spoofed_copy(
                src, tmp, progress=lambda pct, text: events.append((pct, text))
            )

            self.assertTrue(spoofed)
            self.assertEqual(ver, 2700)
            self.assertNotEqual(os.path.normcase(out), os.path.normcase(src))
            with open(src, "rb") as fh:
                self.assertEqual(fh.read(), before)
            with zipfile.ZipFile(out) as zf:
                root = zf.read("content/root.dat")
                meta = zf.read("META-INF/metadata.xml").decode("utf-8")
                self.assertEqual(root[8:12], b"CDRR")
                self.assertIn("<cdr:CoreVersion>2500</cdr:CoreVersion>", meta)
                self.assertIn("<cdr:AppVersion>2730</cdr:AppVersion>", meta)
                self.assertEqual(zf.read("content/data/page1.dat"), b"page-data")
            pcts = [p for p, _ in events]
            self.assertTrue(pcts)
            self.assertEqual(pcts, sorted(pcts))
            self.assertTrue(all(4 <= p <= 18 for p in pcts))

    def test_non_zip_is_passed_through(self):
        with tempfile.TemporaryDirectory(prefix="cdrdsave-test-") as tmp:
            src = os.path.join(tmp, "old.cdr")
            with open(src, "wb") as fh:
                fh.write(b"RIFF not a zip")
            out, ver, spoofed = engine.make_spoofed_copy(src, tmp)
            self.assertEqual(os.path.normcase(out), os.path.normcase(os.path.abspath(src)))
            self.assertIsNone(ver)
            self.assertFalse(spoofed)

    def test_core_version_from_metadata(self):
        with tempfile.TemporaryDirectory(prefix="cdrdsave-test-") as tmp:
            src = os.path.join(tmp, "v27.cdr")
            make_cdr_zip(src, 2700)
            self.assertEqual(engine.detect_source_version(src), 2700)
            with zipfile.ZipFile(src) as zf:
                self.assertEqual(engine.read_core_version(zf), 2700)


class ConvertValidationTests(unittest.TestCase):
    def test_missing_source_and_bad_version_are_rejected(self):
        with tempfile.TemporaryDirectory(prefix="cdrdsave-test-") as tmp:
            with self.assertRaises(RuntimeError):
                engine.convert_file(os.path.join(tmp, "missing.cdr"), 24)
            src = os.path.join(tmp, "input.cdr")
            with open(src, "wb") as fh:
                fh.write(b"data")
            with self.assertRaises(RuntimeError):
                engine.convert_file(src, 0)
            with self.assertRaises(RuntimeError):
                engine.convert_file(src, 26)
            with self.assertRaises(RuntimeError):
                engine.convert_file(src, 24, output=src)

    def test_existing_output_requires_force(self):
        with tempfile.TemporaryDirectory(prefix="cdrdsave-test-") as tmp:
            src = os.path.join(tmp, "input.cdr")
            out = os.path.join(tmp, "out.cdr")
            for p in (src, out):
                with open(p, "wb") as fh:
                    fh.write(b"data")
            with self.assertRaises(FileExistsError):
                engine.convert_file(src, 24, output=out)


class UpdaterHelperTests(unittest.TestCase):
    def test_version_comparison(self):
        self.assertEqual(updater.compare_versions("0.2.0", "0.1.9"), 1)
        self.assertEqual(updater.compare_versions("0.2.0", "0.2.0"), 0)
        self.assertEqual(updater.compare_versions("0.1.0", "0.2.0"), -1)
        self.assertEqual(updater.compare_versions("0.10.0", "0.2.9"), 1)
        self.assertEqual(updater.compare_versions("v0.2.0", "0.2"), 0)

    def test_channel_detection_and_manual_check(self):
        with tempfile.TemporaryDirectory(prefix="cdrdsave-test-") as tmp:
            git_dir = os.path.join(tmp, "gitcopy")
            os.makedirs(os.path.join(git_dir, ".git"))
            with open(os.path.join(git_dir, "VERSION.txt"), "w", encoding="utf-8") as fh:
                fh.write("0.2.0\n")
            self.assertEqual(updater.detect_channel(git_dir), "git")
            self.assertEqual(updater.read_version(Path(git_dir)), "0.2.0")

            npm_dir = os.path.join(tmp, "node_modules", "cdrdsave")
            os.makedirs(npm_dir)
            with open(os.path.join(npm_dir, "VERSION.txt"), "w", encoding="utf-8") as fh:
                fh.write("0.2.0\n")
            self.assertEqual(updater.detect_channel(npm_dir), "npm")

            manual_dir = os.path.join(tmp, "manual")
            os.makedirs(manual_dir)
            with open(os.path.join(manual_dir, "VERSION.txt"), "w", encoding="utf-8") as fh:
                fh.write("0.2.0\n")
            self.assertEqual(updater.detect_channel(manual_dir), "manual")
            result = updater.check_for_updates(Path(manual_dir))
            self.assertTrue(result["ok"])
            self.assertEqual(result["status"], "unavailable")
            self.assertFalse(result["can_apply"])
            self.assertEqual(result["channel"], "manual")


if __name__ == "__main__":
    unittest.main()
