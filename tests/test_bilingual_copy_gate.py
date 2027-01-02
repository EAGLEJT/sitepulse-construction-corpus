import json
import tempfile
import unittest
from pathlib import Path

from tools.bilingual_copy_gate import audit_bilingual_record, audit_jsonl, audit_markdown


class TestBilingualCopyGateV4(unittest.TestCase):
    def test_blocks_mac_defects_cjk_in_en_ocr_pii_simplified(self):
        bad_record = {
            "revision_id": "CAD-BAD-001",
            "issue_or_rfi_zh": "請確認復興南北路與市民大道口之「鍍鋅格栅蓄板」=26组與「設計凰」標註，並核對本圖紙。",
            "issue_or_rfi_en": "Please confirm whether '設計凰' and 'galvanized grating storage plate' on Civic Boulevard in the AFTER version match.",
            "design_change_summary_zh": "新增「頂頂矮牆」與「百年拱橘」。",
            "design_change_summary_en": "The AFTER version adds ground-drawn warning markings and '混凝土刻鋪面'.",
        }
        res = audit_bilingual_record(bad_record)
        rules = {v["rule"] for v in res["hard_violations"]}
        self.assertIn("ZERO_CJK_IN_EN", rules)
        self.assertIn("ZERO_SIMPLIFIED_IN_ZH", rules)
        self.assertIn("ZERO_MAINLAND_TERMS_IN_ZH", rules)
        self.assertIn("ZERO_OCR_GARBAGE", rules)
        self.assertIn("ZERO_LOCATION_PII_LEAK", rules)

    def test_passes_world_class_reforged_record(self):
        good_record = {
            "revision_id": "CAD-GOOD-001",
            "issue_or_rfi_zh": "核對 B-B 剖面圖中 D13 鋼筋 @15cm 之混凝土保護層由 2cm 調整為 3cm 後，既有 210 kg/cm² 混凝土與 5cm 厚第三類密級配瀝青混凝土（AC-20，粒料 <12.5mm）之黏層銜接高程是否與鄰接路面一致。",
            "issue_or_rfi_en": "Verify that increasing concrete cover for D13 rebar @15cm in Section B-B from 2cm to 3cm maintains elevation continuity between the 210 kg/cm² concrete base and the 5cm Class III dense-graded asphalt overlay (AC-20, aggregate <12.5mm).",
            "design_change_summary_zh": "B-B 剖面 D13 鋼筋 @15cm 保護層由 2cm 增至 3cm，並補列 210 kg/cm² 混凝土與 5cm 瀝青黏層標註。",
            "design_change_summary_en": "Increased concrete cover for D13 rebar @15cm in Section B-B from 2cm to 3cm and added 210 kg/cm² concrete plus 5cm asphalt tack-coat callouts.",
        }
        res = audit_bilingual_record(good_record)
        self.assertEqual(res["hard_violations"], [])
        self.assertEqual(res["warnings"], [])

    def test_blocks_robotic_opening_monotony(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "monotone.jsonl"
            rows = []
            for i in range(12):
                rows.append({
                    "revision_id": f"R-{i:03d}",
                    "issue_or_rfi_zh": f"請確認第 {i} 區段 20cm 混凝土基礎厚度是否符合設計規範。",
                    "issue_or_rfi_en": f"Please confirm whether segment {i} 20cm concrete footing depth matches design criteria.",
                    "design_change_summary_zh": f"調整第 {i} 區段基礎厚度為 20cm。",
                    "design_change_summary_en": f"Adjusted segment {i} footing depth to 20cm.",
                })
            p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
            rep = audit_jsonl(p, min_score=90.0)
            self.assertFalse(rep["passed"])
            self.assertIn("ROBOTIC_OPENING_MONOTONY", rep["rule_breakdown"])

    def test_markdown_blocks_legacy_url_and_slop(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad_copy.md"
            p.write_text(
                "In today's fast-paced world, we seamlessly delve into data at https://hookpulse-559279021259.asia-southeast1.run.app/datasets",
                encoding="utf-8",
            )
            rep = audit_markdown(p, lang="en")
            self.assertFalse(rep["passed"])
            rules = {v["rule"] for v in rep["hard_violations"]}
            self.assertIn("STALE_LEGACY_DOMAIN", rules)
            self.assertIn("ZERO_AI_SLOP_EN", rules)


if __name__ == "__main__":
    unittest.main()
