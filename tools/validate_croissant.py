#!/usr/bin/env python3
"""
Zero-dependency MLCommons Croissant 1.1 + Responsible AI (RAI) validator
for SitePulse Construction Multimodal Corpus.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REQUIRED_CORE_FIELDS = [
    "@context",
    "@type",
    "conformsTo",
    "name",
    "version",
    "description",
    "creator",
    "license",
    "distribution",
    "recordSet",
]

REQUIRED_RAI_FIELDS = [
    "rai:dataCollection",
    "rai:dataCollectionType",
    "rai:dataPreprocessingProtocol",
    "rai:dataAnnotationProtocol",
    "rai:personalSensitiveInformation",
    "rai:dataBiases",
    "rai:dataLimitations",
    "rai:dataUseCases",
    "rai:dataSocialImpact",
    "rai:dataMaintenancePlan",
]

PII_LEAK_RE = re.compile(r"(\+886[- ]?\d{2,3}[- ]?\d{3}[- ]?\d{3,4}|\b09\d{2}[- ]?\d{3}[- ]?\d{3}\b)")


def validate_croissant_file(path: str | Path) -> dict:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Croissant file not found: {p}")
    raw = p.read_text(encoding="utf-8")
    doc = json.loads(raw)

    errors: list[str] = []
    for k in REQUIRED_CORE_FIELDS:
        if k not in doc or not doc[k]:
            errors.append(f"Missing required core field: {k}")

    if doc.get("@type") != "sc:Dataset":
        errors.append(f"Expected @type 'sc:Dataset', got {doc.get('@type')!r}")
    if "mlcommons.org/croissant/1." not in str(doc.get("conformsTo", "")):
        errors.append(f"conformsTo must reference MLCommons Croissant 1.x, got {doc.get('conformsTo')!r}")

    ctx = doc.get("@context") or {}
    if ctx.get("rai") != "http://mlcommons.org/croissant/RAI/":
        errors.append("Missing rai namespace in @context")

    for k in REQUIRED_RAI_FIELDS:
        if k not in doc or not doc[k]:
            errors.append(f"Missing required Responsible AI field: {k}")

    dist_ids = set()
    root = p.parent
    for d in doc.get("distribution") or []:
        did = d.get("@id")
        if did:
            dist_ids.add(did)
        cu = d.get("contentUrl") or ""
        if cu and not cu.startswith("http") and not (root / cu).exists():
            errors.append(f"Distribution file not found relative to manifest: {cu}")

    record_sets = doc.get("recordSet") or []
    if len(record_sets) < 3:
        errors.append(f"Expected >= 3 modality recordSets, found {len(record_sets)}")
    for rs in record_sets:
        fields = rs.get("field") or []
        if not fields:
            errors.append(f"RecordSet {rs.get('@id')} has no fields")
        for f in fields:
            src_id = (((f.get("source") or {}).get("fileObject") or {}).get("@id")) or ""
            if src_id and src_id not in dist_ids:
                errors.append(f"Field {f.get('@id')} references unknown distribution @id: {src_id}")

    if PII_LEAK_RE.search(raw):
        errors.append("Potential raw phone PII pattern found in croissant.json")

    return {
        "ok": len(errors) == 0,
        "path": str(p),
        "version": doc.get("version"),
        "conformsTo": doc.get("conformsTo"),
        "recordSetCount": len(record_sets),
        "raiFieldCount": sum(1 for k in doc if k.startswith("rai:")),
        "errors": errors,
    }


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "croissant.json"
    res = validate_croissant_file(target)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
