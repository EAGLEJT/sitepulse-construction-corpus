#!/usr/bin/env python3
"""
SitePulse 30-Second Researcher Benchmark & Integrity Quickstart (Zero Dependencies)

Runs out-of-the-box on this repository's Croissant 1.1 manifest + synthetic examples,
OR pass `--bundle /path/to/extracted_sitepulse_teaser_or_master` to audit & profile
any real delivered SitePulse archive in seconds.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from loaders.sitepulse_loader import (
    SitePulseCADLoader,
    SitePulseEdgeVideoSensorLoader,
    SitePulseQAQCLoader,
    load_jsonl,
)
from tools.validate_croissant import validate_croissant_file
from tools.verify_release import verify_bundle


def run_quickstart(bundle_dir: Path | None = None) -> dict:
    croissant_res = validate_croissant_file(ROOT / "croissant.json")
    synthetic_rows = load_jsonl(ROOT / "schemas" / "examples" / "synthetic_samples.jsonl")
    skus = Counter(r.get("sku", "unknown") for r in synthetic_rows)

    report: dict = {
        "ok": bool(croissant_res["ok"] and len(synthetic_rows) >= 3),
        "croissant": croissant_res,
        "syntheticSchemaCheck": {
            "recordsLoaded": len(synthetic_rows),
            "skusCovered": dict(skus),
        },
        "bundleEvaluation": None,
    }

    if bundle_dir is not None:
        bdir = Path(bundle_dir)
        forensic = verify_bundle(bdir)
        findings = forensic.get("findings") or {}
        counts = forensic.get("counts") or {}
        qaqc = SitePulseQAQCLoader(bdir)
        cad = SitePulseCADLoader(bdir)
        vid = SitePulseEdgeVideoSensorLoader(bdir)
        trades = Counter(r.get("trade", "unspecified") for r in qaqc.records)
        forensic_ok = bool(forensic.get("passed"))
        report["bundleEvaluation"] = {
            "bundlePath": str(bdir),
            "forensicAuditOk": forensic_ok,
            "counts": counts,
            "exifLeaks": len(findings.get("exif_leaks") or []),
            "pdfFontLeaks": len(findings.get("pdf_font_layers") or []),
            "piiOrParseLeaks": len(findings.get("jsonl_pii_or_parse") or []),
            "sha256Mismatches": len(findings.get("sha256_mismatches") or []),
            "qaqcRecords": len(qaqc),
            "qaqcBeforeAfterPairs": len(qaqc.iter_pairs()),
            "cadRevisionRecords": len(cad),
            "edgeVideoRecords": len(vid),
            "topTrades": dict(trades.most_common(10)),
        }
        report["ok"] = bool(report["ok"] and forensic_ok)

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="SitePulse 30-second Croissant + dataloader + forensic quickstart")
    parser.add_argument("--bundle", type=Path, default=None, help="Optional extracted SitePulse Teaser/Master directory")
    args = parser.parse_args()
    res = run_quickstart(args.bundle)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
