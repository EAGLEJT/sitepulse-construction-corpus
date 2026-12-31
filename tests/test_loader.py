import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from loaders import (
    SitePulseCADLoader,
    SitePulseEdgeVideoSensorLoader,
    SitePulseQAQCLoader,
)


class TestSitePulseLoaders(unittest.TestCase):
    def test_qaqc_loader_pairs_and_coco_boxes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "images").mkdir()
            (root / "images" / "before.jpg").write_bytes(b"\xff\xd8\xff\xd9")
            (root / "images" / "after.jpg").write_bytes(b"\xff\xd8\xff\xd9")

            rows = [
                {"sample_id": "S1", "image": "images/before.jpg", "pair_id": "P1", "pair_role": "before_defect", "trade": "concrete"},
                {"sample_id": "S2", "image": "images/after.jpg", "pair_id": "P1", "pair_role": "after_remediation", "trade": "concrete"},
            ]
            (root / "multimodal_pairs.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            coco = {
                "images": [{"id": 1, "file_name": "images/before.jpg"}],
                "categories": [{"id": 7, "name": "concrete_honeycomb"}],
                "annotations": [{"id": 1, "image_id": 1, "category_id": 7, "bbox": [10, 20, 30, 40], "area": 1200}],
            }
            (root / "annotations_coco.json").write_text(json.dumps(coco), encoding="utf-8")

            ds = SitePulseQAQCLoader(root)
            self.assertEqual(len(ds), 2)
            self.assertEqual(len(ds.iter_pairs()), 1)
            pair = ds.iter_pairs()[0]
            self.assertEqual(pair["before"]["coco_boxes"][0]["category_name"], "concrete_honeycomb")
            self.assertTrue(Path(pair["after"]["resolved_image_path"]).exists())

    def test_cad_and_video_sensor_loaders(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "cad").mkdir()
            (root / "videos").mkdir()
            (root / "cad" / "b.pdf").write_bytes(b"%PDF-1.4\n")
            (root / "cad" / "a.pdf").write_bytes(b"%PDF-1.4\n")
            (root / "videos" / "clip.mp4").write_bytes(b"ftypmp42")

            cad_rows = [
                {"revision_id": "C1", "has_visual_geometry_delta": True, "files_before": ["cad/b.pdf"], "files_after": ["cad/a.pdf"], "linked_site_photos": []},
                {"revision_id": "C2", "has_visual_geometry_delta": False, "files_before": ["cad/b.pdf"], "files_after": ["cad/a.pdf"], "linked_site_photos": []},
            ]
            (root / "cad_revisions.jsonl").write_text("\n".join(json.dumps(r) for r in cad_rows) + "\n", encoding="utf-8")

            cad_all = SitePulseCADLoader(root)
            cad_rev = SitePulseCADLoader(root, only_geometry_revisions=True)
            self.assertEqual(len(cad_all), 2)
            self.assertEqual(len(cad_rev), 1)
            self.assertTrue(Path(cad_rev[0]["resolved_before_pdfs"][0]).exists())

            (root / "edge_videos.jsonl").write_text(json.dumps({"clip_id": "V1", "filename": "videos/clip.mp4"}) + "\n", encoding="utf-8")
            (root / "sensor_timeseries.jsonl").write_text(
                json.dumps({"series_id": "T1", "sensor_domain": "rainfall"}) + "\n"
                + json.dumps({"series_id": "T2", "sensor_domain": "rtk_elevation"}) + "\n",
                encoding="utf-8",
            )
            ev = SitePulseEdgeVideoSensorLoader(root)
            self.assertEqual(len(ev), 1)
            self.assertTrue(Path(ev[0]["resolved_video_path"]).exists())
            self.assertEqual(len(ev.sensor_series("rainfall")), 1)


if __name__ == "__main__":
    unittest.main()
