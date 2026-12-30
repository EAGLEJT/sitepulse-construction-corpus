import json
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import verify_release as vr


def make_clean_jpeg() -> bytes:
    # Minimal valid SOI + APP0 + EOI JPEG without APP1/EXIF
    return b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xd9"


def make_exif_jpeg() -> bytes:
    exif = b"Exif\x00\x00MM\x00*\x00\x00\x00\x08"
    seg_len = (len(exif) + 2).to_bytes(2, "big")
    return b"\xff\xd8\xff\xe1" + seg_len + exif + b"\xff\xd9"


class TestVerifyRelease(unittest.TestCase):
    def test_clean_bundle_passes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            jpg = root / "sample.jpg"
            pdf = root / "sheet.pdf"
            jsonl = root / "records.jsonl"
            jpg.write_bytes(make_clean_jpeg())
            pdf.write_bytes(b"%PDF-1.4\n1 0 obj << /Type /XObject /Subtype /Image >> endobj\n%%EOF\n")
            jsonl.write_text('{"record_id":"SYNTHETIC-01","contact":"licensing@sitepulsefoundry.com"}\n', encoding="utf-8")

            manifest = {
                "files": {
                    "sample.jpg": vr.sha256_file(jpg),
                    "sheet.pdf": vr.sha256_file(pdf),
                    "records.jsonl": vr.sha256_file(jsonl),
                }
            }
            (root / "manifest_sha256.json").write_text(json.dumps(manifest), encoding="utf-8")

            report = vr.verify_bundle(root)
            self.assertTrue(report["passed"], report)
            self.assertEqual(report["counts"]["sha256_verified"], 3)

    def test_detects_exif_pdf_font_pii_and_sha_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "dirty.jpg").write_bytes(make_exif_jpeg())
            (root / "text.pdf").write_bytes(b"%PDF-1.4\n1 0 obj << /Type /Font /BaseFont /Helvetica >> endobj\n")
            (root / "leak.jsonl").write_text('{"note":"call 0912-345-678 at 25.033964, 121.564468"}\n', encoding="utf-8")
            (root / "SHA256SUMS.txt").write_text("0" * 64 + "  dirty.jpg\n", encoding="utf-8")

            report = vr.verify_bundle(root)
            self.assertFalse(report["passed"])
            self.assertEqual(len(report["findings"]["exif_leaks"]), 1)
            self.assertEqual(len(report["findings"]["pdf_font_layers"]), 1)
            self.assertGreaterEqual(len(report["findings"]["jsonl_pii_or_parse"]), 2)
            self.assertEqual(len(report["findings"]["sha256_mismatches"]), 1)


if __name__ == "__main__":
    unittest.main()
