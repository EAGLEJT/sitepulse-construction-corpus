#!/usr/bin/env python3
"""Unit tests for SitePulse v2.3.0 Quantitative Eval Harness & Hugging Face Parquet/JSONL Exporter."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.eval_sitepulse_benchmark import (
    compute_bbox_iou,
    evaluate_cad_revision_delta,
    evaluate_coco_detection,
    evaluate_qaqc_causal_closure,
    render_markdown_scorecard,
    run_benchmark,
)
from tools.export_hf_parquet import export_bundle_to_hf


class TestSitePulseEvalHarness(unittest.TestCase):
    def test_bbox_iou_math(self) -> None:
        self.assertAlmostEqual(compute_bbox_iou([0, 0, 10, 10], [0, 0, 10, 10]), 1.0, places=6)
        self.assertAlmostEqual(compute_bbox_iou([0, 0, 10, 10], [20, 20, 10, 10]), 0.0, places=6)
        # Overlap 5x10=50, Union 100+100-50=150 -> IoU=1/3
        self.assertAlmostEqual(compute_bbox_iou([0, 0, 10, 10], [5, 0, 10, 10]), 1.0 / 3.0, places=6)

    def test_coco_detection_perfect_and_duplicate_penalty(self) -> None:
        gt = {
            "img1.jpg": [
                {"category": "concrete_honeycombing", "bbox": [10, 10, 100, 100]},
                {"category": "worker", "bbox": [200, 50, 80, 180]},
            ]
        }
        perfect = {
            "img1.jpg": [
                {"category": "concrete_honeycombing", "bbox": [10, 10, 100, 100], "score": 0.95},
                {"category": "worker", "bbox": [200, 50, 80, 180], "score": 0.90},
            ]
        }
        res_ok = evaluate_coco_detection(gt, perfect)
        self.assertTrue(res_ok["evaluated"])
        self.assertEqual(res_ok["mAP_50"], 1.0)
        self.assertEqual(res_ok["mAP_50_95"], 1.0)
        self.assertEqual(res_ok["f1_50"], 1.0)

        # Duplicate high-confidence false positive reduces precision
        dup = {
            "img1.jpg": [
                {"category": "concrete_honeycombing", "bbox": [10, 10, 100, 100], "score": 0.95},
                {"category": "concrete_honeycombing", "bbox": [12, 12, 98, 98], "score": 0.92},
                {"category": "worker", "bbox": [200, 50, 80, 180], "score": 0.90},
            ]
        }
        res_dup = evaluate_coco_detection(gt, dup)
        self.assertLess(res_dup["precision_50"], 1.0)
        self.assertEqual(res_dup["recall_50"], 1.0)

    def test_qaqc_causal_closure_and_false_pass_hallucination(self) -> None:
        gt = [
            {"sample_id": "S1", "pair_id": "P1", "pair_role": "before_defect", "trade": "structural_concrete"},
            {"sample_id": "S2", "pair_id": "P1", "pair_role": "after_reinspection", "trade": "structural_concrete"},
            {"sample_id": "S3", "pair_id": "P2", "pair_role": "before_defect", "trade": "waterproofing"},
            {"sample_id": "S4", "pair_id": "P2", "pair_role": "after_reinspection", "trade": "waterproofing"},
        ]
        # Model hallucinates "remediated_closed=True" on S3 (an open defect!)
        preds = {
            "S1": {"remediation_closed": False, "trade": "structural_concrete"},
            "S2": {"remediation_closed": True, "trade": "structural_concrete"},
            "S3": {"remediation_closed": True, "trade": "waterproofing"},
            "S4": {"remediation_closed": True, "trade": "waterproofing"},
        }
        res = evaluate_qaqc_causal_closure(gt, preds)
        self.assertEqual(res["stage_accuracy"], 0.75)
        self.assertEqual(res["pair_joint_closure_accuracy"], 0.5)
        self.assertEqual(res["false_pass_hallucination_rate"], 0.5)
        self.assertEqual(res["trade_macro_f1"], 1.0)

    def test_cad_revision_delta_metrics(self) -> None:
        gt = [
            {
                "revision_id": "CAD-1",
                "visual_delta_pct": 12.4,
                "has_visual_geometry_delta": True,
                "design_change_summary_en": "Added D13 dowel bars @100x100cm and 15cm RC slab overlay.",
            },
            {
                "revision_id": "CAD-2",
                "visual_delta_pct": 0.0,
                "has_visual_geometry_delta": False,
                "design_change_summary_en": "Zero geometric revision as-built control sheet.",
            },
        ]
        preds = {
            "CAD-1": {
                "has_visual_geometry_delta": True,
                "visual_delta_pct": 10.4,
                "design_change_summary_en": "Added D13 dowel bars and 15cm overlay.",
            },
            "CAD-2": {
                "has_visual_geometry_delta": False,
                "visual_delta_pct": 0.0,
                "design_change_summary_en": "Zero geometric revision control sheet.",
            },
        }
        res = evaluate_cad_revision_delta(gt, preds)
        self.assertEqual(res["geometry_change_f1"], 1.0)
        self.assertEqual(res["visual_delta_pct_mae"], 1.0)
        self.assertGreater(res["rfi_technical_term_recall"], 0.5)

    def test_oracle_and_null_modes_on_synthetic_samples(self) -> None:
        oracle = run_benchmark(bundle_dir=None, mode="oracle")
        self.assertTrue(oracle["ok"])
        self.assertEqual(oracle["coco_detection"]["mAP_50"], 1.0)
        md = render_markdown_scorecard(oracle)
        self.assertIn("SitePulse Multimodal Benchmark Scorecard", md)

        null_res = run_benchmark(bundle_dir=None, mode="null")
        self.assertTrue(null_res["ok"])
        self.assertEqual(null_res["coco_detection"]["mAP_50"], 0.0)


class TestHuggingFaceParquetExporter(unittest.TestCase):
    def test_synthetic_hf_export_generates_yaml_card_schema_and_sha256_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "hf_out"
            manifest = export_bundle_to_hf(bundle_dir=None, out_dir=out_dir, fmt="auto")
            self.assertTrue(manifest["ok"])
            self.assertGreaterEqual(len(manifest["shards"]), 3)

            readme_text = (out_dir / "README.md").read_text(encoding="utf-8")
            self.assertTrue(readme_text.startswith("---\n"))
            self.assertIn("pretty_name: SitePulse Construction Multimodal Corpus", readme_text)
            self.assertIn("config_name: sd02_qaqc_multimodal", readme_text)
            self.assertIn("from datasets import load_dataset", readme_text)

            for shard in manifest["shards"]:
                shard_file = out_dir / shard["shard_relpath"]
                self.assertTrue(shard_file.is_file(), f"Missing shard: {shard_file}")
                self.assertEqual(len(shard["sha256"]), 64)
                schema_file = shard_file.parent / "arrow_schema.json"
                self.assertTrue(schema_file.is_file())
                schema_obj = json.loads(schema_file.read_text(encoding="utf-8"))
                self.assertGreater(len(schema_obj["fields"]), 4)

    def test_hf_dataset_card_file_present_and_valid_frontmatter(self) -> None:
        card = ROOT / "HF_DATASET_CARD.md"
        self.assertTrue(card.is_file())
        text = card.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("task_categories:", text)
        self.assertIn("https://buy.polar.sh/polar_cl_ubA2wqYRxz1milM1eb2XcVF9L9aSKYLABStvJ0Qzfvr", text)
        self.assertIn("https://buy.polar.sh/polar_cl_uNXxugDKWrMOWl7d5UfI6NzbfyrAuQlRZcNKn1MQOqi", text)


if __name__ == "__main__":
    unittest.main()
