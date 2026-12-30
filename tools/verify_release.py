#!/usr/bin/env python3
"""
SitePulse Data Foundry — Independent Release Compliance & Integrity Verifier
Zero third-party dependencies (Python 3.10+ standard library).

Verifies an extracted SitePulse Evaluation Teaser Pack or Commercial Master Release for:
  1. SHA-256 integrity (manifest_sha256.json or SHA256SUMS.txt if present)
  2. Binary JPEG EXIF / APP1 / GPS segment absence (0 EXIF/GPS leaks)
  3. Binary PDF /Font text-layer absence on rasterized CAD drawings (0 /Font leaks)
  4. JSONL syntax and PII leakage scan (phones, emails, raw WGS84 coordinate pairs)

Usage:
  python3 tools/verify_release.py /path/to/extracted_bundle [--json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

PII_PATTERNS = {
    "tw_mobile_phone": re.compile(r"(?<!\d)09\d{2}[-\s]?\d{3}[-\s]?\d{3}(?!\d)"),
    "email_address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "raw_wgs84_tw": re.compile(r"(?<!\d)(?:2[1-6]\.\d{4,}|12[0-2]\.\d{4,})(?!\d)"),
}

ALLOWED_EMAIL_DOMAINS = ("sitepulsefoundry.com", "example.com")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def jpeg_has_exif_or_gps(path: Path) -> bool:
    """Inspect JPEG APP1/EXIF markers directly at the binary framing layer."""
    data = path.read_bytes()
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return False
    pos = 2
    n = len(data)
    while pos + 4 <= n:
        if data[pos] != 0xFF:
            break
        marker = data[pos + 1]
        if marker in (0xDA, 0xD9):  # SOS or EOI
            break
        if marker in (0x01,) or (0xD0 <= marker <= 0xD7):
            pos += 2
            continue
        seg_len = int.from_bytes(data[pos + 2 : pos + 4], "big")
        if seg_len < 2 or pos + 2 + seg_len > n:
            break
        payload = data[pos + 4 : pos + 2 + seg_len]
        if marker == 0xE1 and (payload.startswith(b"Exif\x00\x00") or b"GPS" in payload[:128]):
            return True
        pos += 2 + seg_len
    return False


def pdf_has_font_layer(path: Path) -> bool:
    """Checks binary PDF streams for /Font dictionary objects (indicates non-rasterized text)."""
    raw = path.read_bytes()
    return bool(re.search(rb"/Font(?:\b|[\s/<\[])", raw))


def scan_jsonl_for_pii(path: Path) -> list[dict]:
    findings = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            json.loads(stripped)
        except json.JSONDecodeError as exc:
            findings.append({"file": path.name, "line": idx, "kind": "invalid_json", "detail": str(exc)})
            continue
        for kind, rx in PII_PATTERNS.items():
            for match in rx.finditer(stripped):
                token = match.group(0)
                if kind == "email_address" and any(token.lower().endswith(f"@{d}") for d in ALLOWED_EMAIL_DOMAINS):
                    continue
                findings.append({"file": path.name, "line": idx, "kind": kind})
    return findings


def verify_sha256_manifest(root: Path) -> tuple[int, list[str]]:
    checked = 0
    mismatches = []
    json_manifest = next(
        (p for p in (root / "sha256_manifest.json", root / "manifest_sha256.json") if p.exists()),
        None,
    )
    txt_manifest = root / "SHA256SUMS.txt"

    if json_manifest is not None:
        data = json.loads(json_manifest.read_text(encoding="utf-8"))
        entries = data.get("files", data) if isinstance(data, dict) else {}
        if isinstance(entries, dict):
            for rel, expected in entries.items():
                if not isinstance(expected, str) or len(expected) != 64:
                    continue
                target = root / rel
                checked += 1
                if not target.exists():
                    mismatches.append(f"MISSING:{rel}")
                elif sha256_file(target) != expected.lower():
                    mismatches.append(f"HASH_MISMATCH:{rel}")
    elif txt_manifest.exists():
        for raw in txt_manifest.read_text(encoding="utf-8").splitlines():
            parts = raw.strip().split(None, 1)
            if len(parts) != 2 or len(parts[0]) != 64:
                continue
            expected, rel = parts[0].lower(), parts[1].lstrip("*").strip()
            target = root / rel
            checked += 1
            if not target.exists():
                mismatches.append(f"MISSING:{rel}")
            elif sha256_file(target) != expected:
                mismatches.append(f"HASH_MISMATCH:{rel}")

    return checked, mismatches


def verify_bundle(root: Path) -> dict:
    jpeg_files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg"))
    pdf_files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf")
    jsonl_files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".jsonl")

    exif_hits = [str(p.relative_to(root)) for p in jpeg_files if jpeg_has_exif_or_gps(p)]
    pdf_font_hits = [str(p.relative_to(root)) for p in pdf_files if pdf_has_font_layer(p)]
    pii_hits = []
    for jf in jsonl_files:
        pii_hits.extend(scan_jsonl_for_pii(jf))

    sha_checked, sha_mismatches = verify_sha256_manifest(root)
    passed = not (exif_hits or pdf_font_hits or pii_hits or sha_mismatches)

    return {
        "bundle": str(root),
        "passed": passed,
        "counts": {
            "jpegs_scanned": len(jpeg_files),
            "pdfs_scanned": len(pdf_files),
            "jsonl_scanned": len(jsonl_files),
            "sha256_verified": sha_checked,
        },
        "findings": {
            "exif_leaks": exif_hits,
            "pdf_font_layers": pdf_font_hits,
            "jsonl_pii_or_parse": pii_hits,
            "sha256_mismatches": sha_mismatches,
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Independent forensic compliance verifier for SitePulse dataset bundles.")
    parser.add_argument("bundle_dir", type=Path, help="Path to extracted SitePulse Teaser or Master directory.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report.")
    args = parser.parse_args(argv)

    if not args.bundle_dir.is_dir():
        print(f"Error: directory not found: {args.bundle_dir}", file=sys.stderr)
        return 2

    report = verify_bundle(args.bundle_dir)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        c = report["counts"]
        f = report["findings"]
        print(f"[SitePulse Verify] {status} — {args.bundle_dir}")
        print(
            f"  Scanned: {c['jpegs_scanned']} JPEGs | {c['pdfs_scanned']} PDFs | "
            f"{c['jsonl_scanned']} JSONL | {c['sha256_verified']} SHA-256 entries"
        )
        print(
            f"  Leaks  : EXIF={len(f['exif_leaks'])} | PDF /Font={len(f['pdf_font_layers'])} | "
            f"JSONL PII/Parse={len(f['jsonl_pii_or_parse'])} | SHA Mismatch={len(f['sha256_mismatches'])}"
        )
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
