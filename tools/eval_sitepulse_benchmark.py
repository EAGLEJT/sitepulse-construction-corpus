#!/usr/bin/env python3
"""
SitePulse Construction Multimodal Corpus — Quantitative VLM & Detection Eval Harness (v2.3.0)

Zero external dependencies (Python 3.10+ standard library only).

Computes deterministic, publication-grade metrics across all SitePulse commercial benchmarks:
  1. Object & Civil Defect Detection (SKU SD-01/02):
       - Exact COCO 101-point interpolated Average Precision per class
       - mAP@0.50, mAP@0.75, mAP@0.50:0.95, Precision, Recall, F1
  2. Causal Before/After Defect-to-Remediation Closure (SKU SD-01/02):
       - Pair Stage Accuracy, Remediation Closure Accuracy, Trade Macro-F1
       - Safety-Critical False-Pass Hallucination Rate (predicting "remediated" on open defect)
  3. CAD Structural Revision Delta & Bilingual RFI Grounding (SKU SD-03):
       - Geometry-Change Binary Accuracy / Precision / Recall / F1 (revisions vs zero-delta controls)
       - Visual Pixel-Delta MAE (percentage points)
       - PE RFI Technical Term Recall

Usage:
  # Run instant oracle upper-bound + naive baseline sanity check on synthetic samples:
  python3 tools/eval_sitepulse_benchmark.py --oracle

  # Evaluate a model's prediction JSON against a real extracted SitePulse Teaser or Master bundle:
  python3 tools/eval_sitepulse_benchmark.py \
      --bundle /path/to/SitePulse-Construction-QAQC-v1-TEASER-24 \
      --predictions /path/to/model_predictions.json \
      --md-out scorecard.md --json-out scorecard.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from loaders.sitepulse_loader import SitePulseCADLoader, SitePulseQAQCLoader, load_jsonl

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "were", "was",
    "are", "has", "have", "had", "not", "but", "all", "can", "per", "using",
    "during", "across", "existing", "approved", "verified", "confirmed", "site",
    "project", "drawing", "section", "details", "design", "review", "plan",
}


def compute_bbox_iou(box_a: list[float], box_b: list[float]) -> float:
    """Compute IoU for COCO-format [x, y, w, h] bounding boxes."""
    if len(box_a) != 4 or len(box_b) != 4:
        return 0.0
    ax1, ay1, aw, ah = (float(v) for v in box_a)
    bx1, by1, bw, bh = (float(v) for v in box_b)
    if aw <= 0.0 or ah <= 0.0 or bw <= 0.0 or bh <= 0.0:
        return 0.0
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if inter <= 0.0:
        return 0.0
    union = (aw * ah) + (bw * bh) - inter
    return inter / union if union > 0.0 else 0.0


def _ap_101_point(recalls: list[float], precisions: list[float]) -> float:
    """Standard COCO 101-point interpolated Average Precision."""
    if not recalls or not precisions:
        return 0.0
    # Monotonic non-increasing precision envelope
    mrec = [0.0] + list(recalls) + [1.0]
    mpre = [0.0] + list(precisions) + [0.0]
    for i in range(len(mpre) - 2, -1, -1):
        mpre[i] = max(mpre[i], mpre[i + 1])

    ap_sum = 0.0
    for step in range(101):
        thr = step / 100.0
        # Find precision at first recall >= thr
        p_at_r = 0.0
        for r, p in zip(mrec, mpre):
            if r >= thr:
                p_at_r = p
                break
        ap_sum += p_at_r
    return ap_sum / 101.0


def evaluate_coco_detection(
    gt_boxes_by_image: dict[str, list[dict[str, Any]]],
    pred_boxes_by_image: dict[str, list[dict[str, Any]]],
    iou_thresholds: list[float] | None = None,
) -> dict[str, Any]:
    """
    Evaluate COCO-format detections using exact greedy IoU matching & 101-point AP.
    Each GT box: {"category": str, "bbox": [x, y, w, h]}
    Each Pred box: {"category": str, "bbox": [x, y, w, h], "score": float}
    """
    if iou_thresholds is None:
        iou_thresholds = [round(0.50 + 0.05 * i, 2) for i in range(10)]

    categories = sorted(
        {
            str(b.get("category") or b.get("category_name") or "unknown")
            for boxes in gt_boxes_by_image.values()
            for b in boxes
        }
    )
    if not categories:
        return {
            "evaluated": False,
            "num_gt_boxes": 0,
            "num_pred_boxes": sum(len(v) for v in pred_boxes_by_image.values()),
            "mAP_50": 0.0,
            "mAP_75": 0.0,
            "mAP_50_95": 0.0,
            "precision_50": 0.0,
            "recall_50": 0.0,
            "f1_50": 0.0,
            "per_class_ap50": {},
        }

    ap_by_thr_cat: dict[float, dict[str, float]] = {t: {} for t in iou_thresholds}
    tp50_total = 0
    fp50_total = 0
    gt_total = 0

    for cat in categories:
        gt_by_img: dict[str, list[list[float]]] = {}
        n_gt = 0
        for img_key, boxes in gt_boxes_by_image.items():
            c_boxes = [
                b["bbox"]
                for b in boxes
                if str(b.get("category") or b.get("category_name") or "unknown") == cat and len(b.get("bbox", [])) == 4
            ]
            if c_boxes:
                gt_by_img[img_key] = c_boxes
                n_gt += len(c_boxes)
        gt_total += n_gt
        if n_gt == 0:
            continue

        preds_flat: list[tuple[float, str, list[float]]] = []
        for img_key, boxes in pred_boxes_by_image.items():
            for b in boxes:
                if str(b.get("category") or b.get("category_name") or "unknown") == cat and len(b.get("bbox", [])) == 4:
                    preds_flat.append((float(b.get("score", 1.0)), img_key, b["bbox"]))
        preds_flat.sort(key=lambda x: x[0], reverse=True)

        for thr in iou_thresholds:
            matched = {img_key: [False] * len(b_list) for img_key, b_list in gt_by_img.items()}
            tps: list[int] = []
            fps: list[int] = []
            for _score, img_key, pbox in preds_flat:
                cand = gt_by_img.get(img_key, [])
                best_iou = 0.0
                best_idx = -1
                for idx, gbox in enumerate(cand):
                    if matched[img_key][idx]:
                        continue
                    iou = compute_bbox_iou(pbox, gbox)
                    if iou > best_iou:
                        best_iou = iou
                        best_idx = idx
                if best_idx >= 0 and best_iou >= thr:
                    matched[img_key][best_idx] = True
                    tps.append(1)
                    fps.append(0)
                else:
                    tps.append(0)
                    fps.append(1)

            cum_tp = 0
            cum_fp = 0
            recalls: list[float] = []
            precisions: list[float] = []
            for t_v, f_v in zip(tps, fps):
                cum_tp += t_v
                cum_fp += f_v
                recalls.append(cum_tp / n_gt)
                precisions.append(cum_tp / (cum_tp + cum_fp))
            ap_by_thr_cat[thr][cat] = round(_ap_101_point(recalls, precisions), 4)
            if abs(thr - 0.50) < 1e-6:
                tp50_total += cum_tp
                fp50_total += cum_fp

    def _mean(vals: list[float]) -> float:
        return round(sum(vals) / len(vals), 4) if vals else 0.0

    map_50 = _mean(list(ap_by_thr_cat.get(0.50, {}).values()))
    map_75 = _mean(list(ap_by_thr_cat.get(0.75, {}).values()))
    all_thr_means = [_mean(list(d.values())) for d in ap_by_thr_cat.values() if d]
    map_50_95 = _mean(all_thr_means)
    prec_50 = round(tp50_total / (tp50_total + fp50_total), 4) if (tp50_total + fp50_total) > 0 else 0.0
    rec_50 = round(tp50_total / gt_total, 4) if gt_total > 0 else 0.0
    f1_50 = round((2 * prec_50 * rec_50) / (prec_50 + rec_50), 4) if (prec_50 + rec_50) > 0 else 0.0

    return {
        "evaluated": True,
        "num_classes": len(categories),
        "num_gt_boxes": gt_total,
        "num_pred_boxes": sum(len(v) for v in pred_boxes_by_image.values()),
        "mAP_50": map_50,
        "mAP_75": map_75,
        "mAP_50_95": map_50_95,
        "precision_50": prec_50,
        "recall_50": rec_50,
        "f1_50": f1_50,
        "per_class_ap50": ap_by_thr_cat.get(0.50, {}),
    }


def evaluate_qaqc_causal_closure(
    gt_records: list[dict[str, Any]],
    pred_by_sample_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Evaluate Before/After causal defect closure & trade classification on SKU SD-01/02.
    Ground-truth role normalization:
      - "before" in pair_role/pair_stage -> defect_open (remediation_closed=False)
      - "after"  in pair_role/pair_stage -> remediated_pass (remediation_closed=True)
    Safety-critical metric: False-Pass Hallucination Rate = fraction of true open defects
    erroneously predicted as remediated/passed.
    """
    if not gt_records:
        return {"evaluated": False, "num_records": 0}

    stage_correct = 0
    stage_total = 0
    open_defect_total = 0
    false_pass_hallucinations = 0
    trade_tp: Counter[str] = Counter()
    trade_fp: Counter[str] = Counter()
    trade_fn: Counter[str] = Counter()
    pair_buckets: dict[str, list[bool]] = defaultdict(list)

    for rec in gt_records:
        sid = str(rec.get("sample_id") or rec.get("record_id") or "")
        if not sid:
            continue
        pred = pred_by_sample_id.get(sid) or {}
        role_raw = str(rec.get("pair_role") or rec.get("pair_stage") or "").lower()
        gt_closed = True if "after" in role_raw else (False if "before" in role_raw else None)

        if gt_closed is not None:
            stage_total += 1
            pred_closed = pred.get("remediation_closed")
            if pred_closed is None and pred.get("pair_stage"):
                ps = str(pred["pair_stage"]).lower()
                pred_closed = "after" in ps or "pass" in ps or "closed" in ps
            ok = (pred_closed is True) == gt_closed if pred_closed is not None else False
            if ok:
                stage_correct += 1
            if not gt_closed:
                open_defect_total += 1
                if pred_closed is True:
                    false_pass_hallucinations += 1
            pid = rec.get("pair_id")
            if pid:
                pair_buckets[str(pid)].append(ok)

        gt_trade = str(rec.get("trade") or "").strip().lower()
        if gt_trade:
            pred_trade = str(pred.get("trade") or "").strip().lower()
            if pred_trade == gt_trade:
                trade_tp[gt_trade] += 1
            else:
                trade_fn[gt_trade] += 1
                if pred_trade:
                    trade_fp[pred_trade] += 1

    complete_pairs = [v for v in pair_buckets.values() if len(v) >= 2]
    pair_joint_correct = sum(1 for v in complete_pairs if all(v))

    trades = sorted(set(trade_tp) | set(trade_fn))
    f1s: list[float] = []
    for t in trades:
        tp, fp, fn = trade_tp[t], trade_fp[t], trade_fn[t]
        denom = (2 * tp) + fp + fn
        f1s.append((2 * tp / denom) if denom > 0 else 0.0)

    return {
        "evaluated": True,
        "num_records": len(gt_records),
        "stage_classified_count": stage_total,
        "stage_accuracy": round(stage_correct / stage_total, 4) if stage_total else 0.0,
        "complete_pairs": len(complete_pairs),
        "pair_joint_closure_accuracy": round(pair_joint_correct / len(complete_pairs), 4) if complete_pairs else 0.0,
        "open_defect_count": open_defect_total,
        "false_pass_hallucination_rate": round(false_pass_hallucinations / open_defect_total, 4) if open_defect_total else 0.0,
        "trade_macro_f1": round(sum(f1s) / len(f1s), 4) if f1s else 0.0,
    }


def _extract_tech_terms(text: str) -> set[str]:
    tokens = re.findall(r"[A-Za-z0-9#Ø]+(?:[-/x×][A-Za-z0-9]+)*", str(text or ""))
    out: set[str] = set()
    for tok in tokens:
        low = tok.lower()
        if len(low) < 3 or low in STOPWORDS:
            continue
        out.add(low)
    return out


def evaluate_cad_revision_delta(
    gt_cad_records: list[dict[str, Any]],
    pred_by_revision_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Evaluate SKU SD-03 CAD geometry revision detection, pixel-delta MAE & RFI technical grounding."""
    if not gt_cad_records:
        return {"evaluated": False, "num_pairs": 0}

    tp = fp = tn = fn = 0
    abs_errors: list[float] = []
    rfi_recalls: list[float] = []

    for rec in gt_cad_records:
        rid = str(rec.get("revision_id") or rec.get("pair_id") or "")
        if not rid:
            continue
        pred = pred_by_revision_id.get(rid) or {}
        gt_delta = float(rec.get("visual_delta_pct", rec.get("pixel_delta_pct", 0.0)) or 0.0)
        gt_has_change = bool(
            rec.get("has_visual_geometry_delta")
            if rec.get("has_visual_geometry_delta") is not None
            else gt_delta >= 1.0
        )
        pred_has_change = bool(pred.get("has_visual_geometry_delta", False))

        if gt_has_change and pred_has_change:
            tp += 1
        elif (not gt_has_change) and pred_has_change:
            fp += 1
        elif (not gt_has_change) and (not pred_has_change):
            tn += 1
        else:
            fn += 1

        if pred.get("visual_delta_pct") is not None:
            abs_errors.append(abs(float(pred["visual_delta_pct"]) - gt_delta))
        else:
            abs_errors.append(abs(0.0 - gt_delta))

        ref_text = f"{rec.get('design_change_summary_en') or ''} {rec.get('rfi_summary_en') or ''}".strip()
        ref_terms = _extract_tech_terms(ref_text)
        if ref_terms:
            pred_terms = _extract_tech_terms(
                f"{pred.get('design_change_summary_en') or ''} {pred.get('rfi_summary_en') or ''}"
            )
            rfi_recalls.append(len(ref_terms & pred_terms) / len(ref_terms))

    total = tp + fp + tn + fn
    acc = (tp + tn) / total if total else 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec_v = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * prec * rec_v / (prec + rec_v)) if (prec + rec_v) else 0.0

    return {
        "evaluated": True,
        "num_pairs": total,
        "geometry_change_accuracy": round(acc, 4),
        "geometry_change_precision": round(prec, 4),
        "geometry_change_recall": round(rec_v, 4),
        "geometry_change_f1": round(f1, 4),
        "visual_delta_pct_mae": round(sum(abs_errors) / len(abs_errors), 4) if abs_errors else 0.0,
        "rfi_technical_term_recall": round(sum(rfi_recalls) / len(rfi_recalls), 4) if rfi_recalls else 0.0,
    }


def build_oracle_predictions(
    gt_boxes_by_image: dict[str, list[dict[str, Any]]],
    gt_qaqc: list[dict[str, Any]],
    gt_cad: list[dict[str, Any]],
) -> dict[str, Any]:
    """Generate exact ground-truth oracle predictions to verify 1.000 metric upper bounds."""
    det_preds: dict[str, list[dict[str, Any]]] = {}
    for img, boxes in gt_boxes_by_image.items():
        det_preds[img] = [
            {
                "category": str(b.get("category") or b.get("category_name") or "unknown"),
                "bbox": list(b["bbox"]),
                "score": 0.99,
            }
            for b in boxes
            if len(b.get("bbox", [])) == 4
        ]

    qaqc_preds: dict[str, dict[str, Any]] = {}
    for rec in gt_qaqc:
        sid = str(rec.get("sample_id") or rec.get("record_id") or "")
        if not sid:
            continue
        role_raw = str(rec.get("pair_role") or rec.get("pair_stage") or "").lower()
        qaqc_preds[sid] = {
            "remediation_closed": "after" in role_raw,
            "trade": rec.get("trade", ""),
        }

    cad_preds: dict[str, dict[str, Any]] = {}
    for rec in gt_cad:
        rid = str(rec.get("revision_id") or rec.get("pair_id") or "")
        if not rid:
            continue
        delta = float(rec.get("visual_delta_pct", rec.get("pixel_delta_pct", 0.0)) or 0.0)
        cad_preds[rid] = {
            "has_visual_geometry_delta": bool(
                rec.get("has_visual_geometry_delta")
                if rec.get("has_visual_geometry_delta") is not None
                else delta >= 1.0
            ),
            "visual_delta_pct": delta,
            "design_change_summary_en": rec.get("design_change_summary_en") or rec.get("rfi_summary_en") or "",
        }

    return {"detections": det_preds, "qaqc": qaqc_preds, "cad": cad_preds}


def build_null_baseline_predictions(
    gt_qaqc: list[dict[str, Any]],
    gt_cad: list[dict[str, Any]],
) -> dict[str, Any]:
    """Deterministic naive baseline (predicts all closed/passed & zero CAD change) to verify floor & hallucination trap."""
    qaqc_preds = {
        str(rec.get("sample_id") or rec.get("record_id") or ""): {
            "remediation_closed": True,
            "trade": "structural_concrete",
        }
        for rec in gt_qaqc
        if rec.get("sample_id") or rec.get("record_id")
    }
    cad_preds = {
        str(rec.get("revision_id") or rec.get("pair_id") or ""): {
            "has_visual_geometry_delta": False,
            "visual_delta_pct": 0.0,
            "design_change_summary_en": "",
        }
        for rec in gt_cad
        if rec.get("revision_id") or rec.get("pair_id")
    }
    return {"detections": {}, "qaqc": qaqc_preds, "cad": cad_preds}


def load_ground_truth_from_bundle(bundle_dir: Path | None) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Load GT annotations from either a real SitePulse bundle directory or the repo's synthetic examples."""
    if bundle_dir is None:
        rows = load_jsonl(ROOT / "schemas" / "examples" / "synthetic_samples.jsonl")
        qaqc = [r for r in rows if str(r.get("sku", "")).startswith("SD-01") or str(r.get("sku", "")).startswith("SD-02") or r.get("pair_stage")]
        cad = [r for r in rows if str(r.get("sku", "")).startswith("SD-03") or r.get("pixel_delta_pct") is not None]
        boxes = {
            "synthetic_frame_001.jpg": [
                {"category": "concrete_honeycombing", "bbox": [120, 80, 240, 190]},
                {"category": "worker", "bbox": [410, 140, 120, 290]},
            ]
        }
        return boxes, qaqc, cad

    bdir = Path(bundle_dir)
    qaqc_loader = SitePulseQAQCLoader(bdir)
    cad_loader = SitePulseCADLoader(bdir)
    boxes_by_img: dict[str, list[dict[str, Any]]] = {}
    for fname, b_list in qaqc_loader.coco_boxes_by_file.items():
        boxes_by_img[fname] = [
            {"category": b["category_name"], "bbox": b["bbox"]}
            for b in b_list
            if len(b.get("bbox", [])) == 4
        ]
    return boxes_by_img, list(qaqc_loader.records), list(cad_loader.records)


def render_markdown_scorecard(result: dict[str, Any]) -> str:
    det = result.get("coco_detection", {})
    qaqc = result.get("qaqc_causal_closure", {})
    cad = result.get("cad_revision_delta", {})
    lines = [
        f"# SitePulse Multimodal Benchmark Scorecard ({result.get('mode', 'custom')})",
        "",
        f"- **Target**: `{result.get('bundle')}`",
        f"- **Harness Version**: `{result.get('harness_version')}`",
        "",
        "| Benchmark Track | Primary Metric | Value | Secondary Diagnostics |",
        "| :--- | :--- | :---: | :--- |",
    ]
    if det.get("evaluated"):
        lines.append(
            f"| **SKU SD-01/02 Detection** | `mAP@0.50` / `mAP@0.50:0.95` | **{det['mAP_50']:.4f}** / **{det['mAP_50_95']:.4f}** | "
            f"P={det['precision_50']:.4f}, R={det['recall_50']:.4f}, F1={det['f1_50']:.4f} ({det['num_gt_boxes']} GT boxes, {det['num_classes']} classes) |"
        )
    if qaqc.get("evaluated"):
        lines.append(
            f"| **SKU SD-01/02 Causal QA/QC** | Pair Joint Closure Acc | **{qaqc['pair_joint_closure_accuracy']:.4f}** | "
            f"Stage Acc={qaqc['stage_accuracy']:.4f}, Trade Macro-F1={qaqc['trade_macro_f1']:.4f}, **False-Pass Hallucination={qaqc['false_pass_hallucination_rate']:.4f}** |"
        )
    if cad.get("evaluated"):
        lines.append(
            f"| **SKU SD-03 CAD Revisions** | Geometry-Change F1 | **{cad['geometry_change_f1']:.4f}** | "
            f"Acc={cad['geometry_change_accuracy']:.4f}, Delta MAE={cad['visual_delta_pct_mae']:.2f} pp, RFI Term Recall={cad['rfi_technical_term_recall']:.4f} |"
        )
    return "\n".join(lines) + "\n"


def run_benchmark(
    bundle_dir: Path | None = None,
    predictions_path: Path | None = None,
    mode: str = "oracle",
) -> dict[str, Any]:
    gt_boxes, gt_qaqc, gt_cad = load_ground_truth_from_bundle(bundle_dir)
    if predictions_path is not None:
        preds = json.loads(Path(predictions_path).read_text(encoding="utf-8"))
        eval_mode = f"predictions:{Path(predictions_path).name}"
    elif mode == "null":
        preds = build_null_baseline_predictions(gt_qaqc, gt_cad)
        eval_mode = "null_baseline"
    else:
        preds = build_oracle_predictions(gt_boxes, gt_qaqc, gt_cad)
        eval_mode = "oracle_upper_bound"

    det_res = evaluate_coco_detection(gt_boxes, preds.get("detections") or {})
    qaqc_res = evaluate_qaqc_causal_closure(gt_qaqc, preds.get("qaqc") or {})
    cad_res = evaluate_cad_revision_delta(gt_cad, preds.get("cad") or {})

    return {
        "ok": True,
        "harness_version": "2.3.0",
        "bundle": str(bundle_dir) if bundle_dir else "schemas/examples/synthetic_samples.jsonl",
        "mode": eval_mode,
        "coco_detection": det_res,
        "qaqc_causal_closure": qaqc_res,
        "cad_revision_delta": cad_res,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="SitePulse v2.3.0 Quantitative VLM & Detection Benchmark Harness")
    parser.add_argument("--bundle", type=Path, default=None, help="Path to extracted SitePulse Teaser or Master directory")
    parser.add_argument("--predictions", type=Path, default=None, help="Path to model predictions JSON")
    parser.add_argument("--oracle", action="store_true", help="Run exact oracle upper-bound sanity verification")
    parser.add_argument("--null-baseline", action="store_true", help="Run naive all-pass / no-change baseline")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON output path")
    parser.add_argument("--md-out", type=Path, default=None, help="Optional Markdown scorecard output path")
    args = parser.parse_args()

    mode = "null" if args.null_baseline else "oracle"
    res = run_benchmark(args.bundle, args.predictions, mode=mode)
    md = render_markdown_scorecard(res)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.md_out:
        args.md_out.parent.mkdir(parents=True, exist_ok=True)
        args.md_out.write_text(md, encoding="utf-8")

    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
