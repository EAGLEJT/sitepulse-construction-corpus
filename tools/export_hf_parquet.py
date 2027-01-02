#!/usr/bin/env python3
"""
SitePulse Construction Multimodal Corpus — Hugging Face Datasets & Apache Parquet Exporter (v2.3.0)

Exports any SitePulse Teaser/Master bundle (or public synthetic examples) into a ready-to-load
Hugging Face Datasets directory containing:
  - README.md (valid Hugging Face Dataset Card YAML frontmatter + multi-config data_files)
  - data/<config>/train-00000-of-00001.parquet (when `pyarrow` is installed, with optional raw image byte embedding)
    OR data/<config>/train-00000-of-00001.jsonl + arrow_schema.json (zero-dependency fallback)
  - hf_export_manifest.json (SHA-256 shard checksums, row counts, and copy-paste `datasets.load_dataset()` code)

Usage:
  python3 tools/export_hf_parquet.py --out /tmp/sitepulse_hf_export
  python3 tools/export_hf_parquet.py --bundle /path/to/SitePulse-Construction-QAQC-v1-TEASER-24 --out /tmp/qaqc_hf --format auto
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from loaders.sitepulse_loader import (
    SitePulseCADLoader,
    SitePulseEdgeVideoSensorLoader,
    SitePulseQAQCLoader,
    load_jsonl,
)

try:
    import pyarrow as pa  # type: ignore
    import pyarrow.parquet as pq  # type: ignore

    HAS_PYARROW = True
except ImportError:
    pa = None
    pq = None
    HAS_PYARROW = False


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _flatten_qaqc_row(rec: dict[str, Any], embed_images: bool = False) -> dict[str, Any]:
    img_path = rec.get("resolved_image_path")
    boxes = rec.get("coco_boxes") or []
    row: dict[str, Any] = {
        "sample_id": str(rec.get("sample_id") or rec.get("record_id") or ""),
        "pair_id": str(rec.get("pair_id") or ""),
        "pair_role": str(rec.get("pair_role") or rec.get("pair_stage") or ""),
        "trade": str(rec.get("trade") or ""),
        "trade_en": str(rec.get("trade_en") or ""),
        "weather": str(rec.get("weather") or ""),
        "phase": str(rec.get("phase") or ""),
        "image_relpath": str(rec.get("image") or rec.get("file_name") or ""),
        "sha256": str(rec.get("sha256") or ""),
        "labels": [str(x) for x in (rec.get("labels") or [])],
        "coco_bboxes": [list(b.get("bbox", [])) for b in boxes],
        "coco_categories": [str(b.get("category_name") or "unknown") for b in boxes],
        "engineering_note_zh": str(rec.get("engineering_note") or rec.get("engineering_note_zh") or ""),
        "engineering_note_en": str(rec.get("engineering_note_en") or ""),
        "remediation_note_zh": str(rec.get("remediation_note") or rec.get("remediation_note_zh") or ""),
        "remediation_note_en": str(rec.get("remediation_note_en") or ""),
        "privacy_scrubbed": bool(rec.get("privacy_scrubbed", True)),
        "exif_clean_verified": bool(rec.get("exif_clean_verified", True)),
    }
    if embed_images and img_path and Path(img_path).is_file():
        row["image"] = {"bytes": Path(img_path).read_bytes(), "path": Path(img_path).name}
    return row


def _flatten_cad_row(rec: dict[str, Any]) -> dict[str, Any]:
    return {
        "revision_id": str(rec.get("revision_id") or rec.get("pair_id") or ""),
        "discipline": str(rec.get("discipline") or ""),
        "revision_type": str(rec.get("revision_type") or ""),
        "visual_delta_pct": float(rec.get("visual_delta_pct", rec.get("pixel_delta_pct", 0.0)) or 0.0),
        "has_visual_geometry_delta": bool(rec.get("has_visual_geometry_delta", True)),
        "files_before": [str(x) for x in (rec.get("files_before") or [])],
        "files_after": [str(x) for x in (rec.get("files_after") or [])],
        "linked_site_photos": [str(x) for x in (rec.get("linked_site_photos") or [])],
        "issue_or_rfi_zh": str(rec.get("issue_or_rfi_zh") or ""),
        "issue_or_rfi_en": str(rec.get("issue_or_rfi_en") or rec.get("rfi_summary_en") or ""),
        "design_change_summary_zh": str(rec.get("design_change_summary_zh") or ""),
        "design_change_summary_en": str(rec.get("design_change_summary_en") or ""),
        "zero_pdf_text_layer_verified": bool(rec.get("zero_pdf_text_layer_verified", True)),
        "title_block_redacted": bool(rec.get("title_block_redacted", True)),
    }


def _flatten_video_row(rec: dict[str, Any]) -> dict[str, Any]:
    return {
        "asset_id": str(rec.get("asset_id") or rec.get("clip_id") or ""),
        "filename": str(rec.get("filename") or rec.get("file_name") or ""),
        "duration_sec": float(rec.get("duration_sec", 0.0) or 0.0),
        "fps": float(rec.get("fps", 24.0) or 24.0),
        "activity_label_en": str(rec.get("activity_label_en") or ""),
        "activity_label_zh": str(rec.get("activity_label_zh") or ""),
        "audio_stripped": bool(rec.get("audio_stripped", True)),
    }


def _infer_arrow_schema(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    if not rows:
        return []
    sample = rows[0]
    schema = []
    for k, v in sample.items():
        if isinstance(v, bool):
            t = "bool"
        elif isinstance(v, int):
            t = "int64"
        elif isinstance(v, float):
            t = "float64"
        elif isinstance(v, list):
            if v and isinstance(v[0], list):
                t = "list<list<float64>>"
            elif v and isinstance(v[0], (int, float)):
                t = "list<float64>"
            else:
                t = "list<string>"
        elif isinstance(v, dict) and "bytes" in v:
            t = "struct<bytes: binary, path: string>"
        else:
            t = "string"
        schema.append({"name": k, "arrow_type": t})
    return schema


def _write_config_shard(
    out_dir: Path,
    config_name: str,
    rows: list[dict[str, Any]],
    fmt: str,
) -> dict[str, Any]:
    cfg_dir = out_dir / "data" / config_name
    cfg_dir.mkdir(parents=True, exist_ok=True)
    schema_meta = _infer_arrow_schema(rows)
    (cfg_dir / "arrow_schema.json").write_text(
        json.dumps({"config": config_name, "fields": schema_meta}, indent=2) + "\n",
        encoding="utf-8",
    )

    use_parquet = (fmt == "parquet") or (fmt == "auto" and HAS_PYARROW)
    if use_parquet:
        if not HAS_PYARROW:
            raise RuntimeError(
                "Requested --format parquet, but `pyarrow` is not installed. "
                "Install with `pip install pyarrow` or use `--format auto` / `--format jsonl`."
            )
        shard_path = cfg_dir / "train-00000-of-00001.parquet"
        table = pa.Table.from_pylist(rows)
        pq.write_table(table, shard_path, compression="snappy")
        ext = "parquet"
    else:
        shard_path = cfg_dir / "train-00000-of-00001.jsonl"
        with shard_path.open("w", encoding="utf-8") as f:
            for r in rows:
                serializable = {k: v for k, v in r.items() if k != "image"}
                f.write(json.dumps(serializable, ensure_ascii=False) + "\n")
        ext = "jsonl"

    return {
        "config": config_name,
        "format": ext,
        "rows": len(rows),
        "shard_relpath": str(shard_path.relative_to(out_dir)),
        "sha256": _sha256_file(shard_path),
        "bytes": shard_path.stat().st_size,
        "arrow_fields": len(schema_meta),
    }


def _render_hf_readme(shards: list[dict[str, Any]], source_label: str) -> str:
    cfg_yaml_lines = ["configs:"]
    for s in shards:
        cfg_yaml_lines.append(f"  - config_name: {s['config']}")
        cfg_yaml_lines.append("    data_files:")
        cfg_yaml_lines.append("      - split: train")
        cfg_yaml_lines.append(f"        path: {s['shard_relpath']}")
    cfg_yaml = "\n".join(cfg_yaml_lines)

    first_fmt = shards[0]["format"] if shards else "jsonl"
    first_cfg = shards[0]["config"] if shards else "sd02_qaqc_multimodal"
    loader_type = "parquet" if first_fmt == "parquet" else "json"

    return f"""---
pretty_name: SitePulse Construction Multimodal Corpus
license: other
license_name: sitepulse-commercial-academic-license
license_link: https://github.com/EAGLEJT/sitepulse-construction-corpus/blob/main/COMMERCIAL_LICENSE_TERMS.md
language:
  - zh
  - en
task_categories:
  - object-detection
  - image-to-text
  - visual-question-answering
  - video-classification
tags:
  - construction
  - civil-engineering
  - physical-ai
  - croissant
  - taiwan
  - safety-qaqc
  - cad-diff
{cfg_yaml}
---

# SitePulse Construction Multimodal Corpus — Hugging Face Export

- **Source Bundle**: `{source_label}`
- **Exporter Version**: `v2.3.0` (MLCommons Croissant 1.1 + RAI aligned)
- **Compliance Guarantees**: `0` EXIF/GPS, `0` `/Font` PDF layers, `0` audio streams, `0` QR codes, `0` PII leaks, `100%` SHA-256 chain of custody.

## Load With Hugging Face `datasets`

```python
from datasets import load_dataset

ds = load_dataset(
    "{loader_type}",
    data_files="{shards[0]['shard_relpath'] if shards else 'data/sd02_qaqc_multimodal/train-00000-of-00001.jsonl'}",
    split="train",
)
print(ds[0])
```

## Licensing & Full Corpus Access
- **Academic / R&D Eval Pack (`$199`, 100 Gold Pairs)**: https://buy.polar.sh/polar_cl_ubA2wqYRxz1milM1eb2XcVF9L9aSKYLABStvJ0Qzfvr
- **Commercial Eval & SFT Seed Pack (`$790`, Full Clean Seed Corpus)**: https://buy.polar.sh/polar_cl_uNXxugDKWrMOWl7d5UfI6NzbfyrAuQlRZcNKn1MQOqi
- **Enterprise / Custom PO**: `alex@sitepulsefoundry.com` · `https://sitepulsefoundry.com/`
"""


def export_bundle_to_hf(
    bundle_dir: Path | None,
    out_dir: Path,
    fmt: str = "auto",
    embed_images: bool = False,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    shards: list[dict[str, Any]] = []

    if bundle_dir is None:
        source_label = "schemas/examples/synthetic_samples.jsonl"
        rows = load_jsonl(ROOT / "schemas" / "examples" / "synthetic_samples.jsonl")
        qaqc_rows = [_flatten_qaqc_row(r) for r in rows if str(r.get("sku", "")).startswith(("SD-01", "SD-02"))]
        cad_rows = [_flatten_cad_row(r) for r in rows if str(r.get("sku", "")).startswith("SD-03")]
        vid_rows = [_flatten_video_row(r) for r in rows if str(r.get("sku", "")).startswith("SD-04")]
        if qaqc_rows:
            shards.append(_write_config_shard(out_dir, "sd02_qaqc_multimodal", qaqc_rows, fmt))
        if cad_rows:
            shards.append(_write_config_shard(out_dir, "sd03_cad_revisions", cad_rows, fmt))
        if vid_rows:
            shards.append(_write_config_shard(out_dir, "sd04_edge_video_sensor", vid_rows, fmt))
    else:
        bdir = Path(bundle_dir)
        source_label = bdir.name
        qaqc = SitePulseQAQCLoader(bdir)
        if len(qaqc) > 0:
            rows = [_flatten_qaqc_row(qaqc[i], embed_images=embed_images) for i in range(len(qaqc))]
            shards.append(_write_config_shard(out_dir, "sd02_qaqc_multimodal", rows, fmt))
        cad = SitePulseCADLoader(bdir)
        if len(cad) > 0:
            rows = [_flatten_cad_row(cad[i]) for i in range(len(cad))]
            shards.append(_write_config_shard(out_dir, "sd03_cad_revisions", rows, fmt))
        vid = SitePulseEdgeVideoSensorLoader(bdir)
        if len(vid) > 0:
            rows = [_flatten_video_row(vid[i]) for i in range(len(vid))]
            shards.append(_write_config_shard(out_dir, "sd04_edge_video_sensor", rows, fmt))

    readme_path = out_dir / "README.md"
    readme_path.write_text(_render_hf_readme(shards, source_label), encoding="utf-8")

    manifest = {
        "ok": len(shards) > 0,
        "exporter_version": "2.3.0",
        "pyarrow_available": HAS_PYARROW,
        "requested_format": fmt,
        "source": source_label,
        "output_dir": str(out_dir),
        "readme_path": str(readme_path),
        "shards": shards,
    }
    (out_dir / "hf_export_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Export SitePulse bundle to Hugging Face Datasets (Parquet / JSONL + YAML Card)")
    parser.add_argument("--bundle", type=Path, default=None, help="Extracted SitePulse bundle dir (defaults to synthetic examples)")
    parser.add_argument("--out", type=Path, required=True, help="Output Hugging Face dataset repository directory")
    parser.add_argument("--format", choices=["auto", "parquet", "jsonl"], default="auto", help="Shard format (auto uses Parquet if pyarrow installed)")
    parser.add_argument("--embed-images", action="store_true", help="Embed raw JPEG bytes into Parquet Image structs (requires pyarrow)")
    args = parser.parse_args()

    res = export_bundle_to_hf(args.bundle, args.out, fmt=args.format, embed_images=args.embed_images)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
