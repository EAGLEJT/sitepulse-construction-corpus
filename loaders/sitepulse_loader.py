#!/usr/bin/env python3
"""
SitePulse Data Foundry — Zero-Dependency Multimodal Dataloaders (Python 3.10+ / PyTorch-Compatible)

Supports all three audited SitePulse release modalities out-of-the-box:
  1. SKU SD-01 / SD-02: SitePulseQAQCLoader (Before/After causal defect pairs + COCO boxes)
  2. SKU SD-03        : SitePulseCADLoader (CAD drawing revision deltas + linked field photos + bilingual RFIs)
  3. SKU SD-04        : SitePulseEdgeVideoSensorLoader (Muted H.264 action clips + relative-time telemetry series)

Every loader implements `__len__` and `__getitem__` so it plugs directly into
`torch.utils.data.DataLoader` without requiring `torch` at import time.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not path.exists():
        return records
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s:
            records.append(json.loads(s))
    return records


def _resolve_rel(root: Path, rel: str | None) -> str | None:
    if not rel:
        return None
    candidate = root / rel
    if candidate.exists():
        return str(candidate)
    # Fallback for filenames without subfolder prefix
    for sub in ("images", "cad", "videos"):
        alt = root / sub / Path(rel).name
        if alt.exists():
            return str(alt)
    return str(candidate)


class SitePulseQAQCLoader:
    """Loads SKU SD-01/02 multimodal QA/QC records, COCO boxes, and matched Before/After pairs."""

    def __init__(self, bundle_dir: str | Path, jsonl_name: str = "multimodal_pairs.jsonl") -> None:
        self.root = Path(bundle_dir)
        self.records = load_jsonl(self.root / jsonl_name)
        self.coco_categories: dict[int, str] = {}
        self.coco_boxes_by_file: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self._load_coco()
        self.pairs = self._group_before_after_pairs()

    def _load_coco(self) -> None:
        coco_path = self.root / "annotations_coco.json"
        if not coco_path.exists():
            return
        coco = json.loads(coco_path.read_text(encoding="utf-8"))
        for cat in coco.get("categories", []):
            self.coco_categories[int(cat["id"])] = str(cat["name"])
        img_id_to_name = {
            int(img["id"]): Path(str(img["file_name"])).name
            for img in coco.get("images", [])
        }
        for ann in coco.get("annotations", []):
            fname = img_id_to_name.get(int(ann["image_id"]))
            if fname:
                self.coco_boxes_by_file[fname].append(
                    {
                        "category_id": int(ann["category_id"]),
                        "category_name": self.coco_categories.get(int(ann["category_id"]), "unknown"),
                        "bbox": ann.get("bbox", []),
                        "area": ann.get("area"),
                    }
                )

    def _group_before_after_pairs(self) -> list[dict[str, Any]]:
        buckets: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
        for rec in self.records:
            pid = rec.get("pair_id")
            if not pid:
                continue
            role = str(rec.get("pair_role") or rec.get("pair_stage") or "").lower()
            if "before" in role:
                buckets[pid]["before"] = self._enrich_record(rec)
            elif "after" in role:
                buckets[pid]["after"] = self._enrich_record(rec)
        return [
            {"pair_id": pid, "before": grp["before"], "after": grp["after"]}
            for pid, grp in sorted(buckets.items())
            if "before" in grp and "after" in grp
        ]

    def _enrich_record(self, rec: dict[str, Any]) -> dict[str, Any]:
        rel_img = rec.get("image") or rec.get("file_name")
        fname = Path(str(rel_img)).name if rel_img else ""
        enriched = dict(rec)
        enriched["resolved_image_path"] = _resolve_rel(self.root, rel_img)
        enriched["coco_boxes"] = list(self.coco_boxes_by_file.get(fname, []))
        return enriched

    def __len__(self) -> int:
        return len(self.records)

    def __getitem__(self, idx: int) -> dict[str, Any]:
        return self._enrich_record(self.records[idx])

    def iter_pairs(self) -> list[dict[str, Any]]:
        return list(self.pairs)


class SitePulseCADLoader:
    """Loads SKU SD-03 CAD drawing revision deltas, linked site photos, and bilingual RFIs."""

    def __init__(
        self,
        bundle_dir: str | Path,
        jsonl_name: str = "cad_revisions.jsonl",
        only_geometry_revisions: bool = False,
    ) -> None:
        self.root = Path(bundle_dir)
        raw = load_jsonl(self.root / jsonl_name)
        if only_geometry_revisions:
            raw = [
                r for r in raw
                if r.get("has_visual_geometry_delta") is True or r.get("revision_type") == "geometry_revision"
            ]
        self.records = raw

    def __len__(self) -> int:
        return len(self.records)

    def __getitem__(self, idx: int) -> dict[str, Any]:
        rec = dict(self.records[idx])
        before_list = rec.get("files_before") or ([rec["before_pdf"]] if rec.get("before_pdf") else [])
        after_list = rec.get("files_after") or ([rec["after_pdf"]] if rec.get("after_pdf") else [])
        photos = rec.get("linked_site_photos") or []
        rec["resolved_before_pdfs"] = [_resolve_rel(self.root, p) for p in before_list]
        rec["resolved_after_pdfs"] = [_resolve_rel(self.root, p) for p in after_list]
        rec["resolved_site_photos"] = [_resolve_rel(self.root, p) for p in photos]
        return rec


class SitePulseEdgeVideoSensorLoader:
    """Loads SKU SD-04 muted H.264 action videos and relative-time hydraulic/RTK telemetry series."""

    def __init__(
        self,
        bundle_dir: str | Path,
        video_jsonl: str = "edge_videos.jsonl",
        sensor_jsonl: str = "sensor_timeseries.jsonl",
    ) -> None:
        self.root = Path(bundle_dir)
        self.videos = load_jsonl(self.root / video_jsonl)
        self.sensors = load_jsonl(self.root / sensor_jsonl)

    def __len__(self) -> int:
        return len(self.videos)

    def __getitem__(self, idx: int) -> dict[str, Any]:
        rec = dict(self.videos[idx])
        rel = rec.get("filename") or rec.get("file_name")
        rec["resolved_video_path"] = _resolve_rel(self.root, rel)
        return rec

    def sensor_series(self, domain: str | None = None) -> list[dict[str, Any]]:
        if not domain:
            return list(self.sensors)
        return [s for s in self.sensors if str(s.get("sensor_domain", "")).lower() == domain.lower()]
