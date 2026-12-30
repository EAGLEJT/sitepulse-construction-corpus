# SitePulse Data Foundry — Enterprise Dataset Datasheet
## Dataset: `SitePulse-Construction-QAQC-v1` (`v1.0.1`) — Commercial Master Batch v1.0.1 (384 Audited Samples)

- **Publisher**: SitePulse Data Foundry (Taiwan Civil & Hydraulic Engineering Field Intelligence)
- **Audit & Packaging Timestamp (UTC)**: `2026-12-29T15:52:17.141157+00:00`
- **Catalog Portal & Licensing Inquiry**: https://sitepulse-foundry.cloud.run/datasets
- **License Type**: Commercial Non-Exclusive AI Training License / Academic Research License / Optional 12-Month Exclusive Window

---

## 1. Executive Summary / 資料集核心亮點

| Metric / 指標 | Value / 數值 | Commercial Significance / 商業與訓練價值 |
| --- | --- | --- |
| **Total Audited Images / 總影像數** | **384** | 100% real-world Taiwan civil, structural & hydraulic jobsite imagery (up to 1920×1440) |
| **Matched Before/After QA/QC Pairs / 改善前後配對** | **135 pairs (270 frames)** | Rare causal visual reasoning pairs (Defect Discovery → Remediation → Reinspection Pass) |
| **Multimodal Engineering Notes / 工程推論配對** | **384** | Authentic supervisor inspection & remediation notes linked 1:1 with images |
| **COCO Object Bounding Boxes / 物件框選標註** | **661 boxes (7 classes)** | `worker`, `high_vis_vest`, `construction_truck`, `heavy_vehicle`, `site_vehicle`, `traffic_signal`, `motorcycle` |
| **Instrument & Sensor-Linked Samples / 儀器感測器配對** | **14** | Eddy-Current DFT coating thickness (CNS 15200-1-7), riverbank geotechnical tiltmeter/settlement, British Pendulum skid tester (BPN) |
| **Rare Weather & Low-Light Scenes / 稀缺天候與夜間場景** | **58** | Nighttime urban excavation, rainy/wet safety lamps, flood ponding, typhoon floodgate & post-typhoon inspection |

---

## 2. Domain & Environmental Distribution / 領域與天候分布

### Engineering Trades / 工程專業分布
- `structural_concrete` (Structural Concrete & Rebar): **161** images
- `hydraulic_civil` (Hydraulic, Flood Control & Drainage Civil): **82** images
- `occupational_safety` (Jobsite Occupational Safety & Traffic Control): **78** images
- `earthwork_geotech` (Earthwork, Sheet-Piling & Geotech): **31** images
- `pavement_civil` (Asphalt Pavement & Roadway Markings): **16** images
- `steel_metalwork` (Steelwork & Protective Coating): **14** images
- `waterproofing` (Waterproofing & Architectural Finishes): **2** images

### Lighting & Weather Conditions / 光線與天候分布
- `daylight` (Daylight): **322** images
- `night` (Night / Low-Light): **30** images
- `overcast_wet` (Overcast / Wet Surface): **10** images
- `rain_overcast` (Rain / Post-Typhoon Overcast): **10** images
- `rain_typhoon` (Heavy Rain / Typhoon Warning): **8** images
- `overcast` (Overcast): **4** images

---

## 3. Privacy, Provenance & Compliance Audit / 隱私合規與去識別化稽核

- **Origin & Clean IP Chain**: 100% originally captured during private engineering supervision & QA/QC workflows in Taiwan. NDA-restricted client sites and defense/critical-infrastructure sites are excluded prior to staging.
- **Visual Anonymization (Edge-Processed)**: Faces (workers and background pedestrians), vehicle license plates, contractor vest logos, and construction site signboards have been Gaussian-blurred locally prior to cloud transfer.
- **Metadata & EXIF Scrubbing**: Verified **0 / 384** images contain JPEG EXIF, GPS, XMP, APP1–APP15, or COM metadata segments.
- **Text PII Scrubbing**: Verified **0 / 384** text records contain real entity names, client agency names, personal names, addresses, phone numbers, emails, tax IDs, or residual raw dates. All project/site/contractor references are anonymized (`[PROJECT_XX]`, `[SITE_X]`, `[CONTRACTOR_XX]`).
- **Cryptographic Integrity**: Every image and JSON artifact is SHA-256 hashed in `sha256_manifest.json`.

---

## 4. Schema & File Structure / 檔案結構與欄位規格

```text
├── images/                     # Clean anonymized JPEGs (zero EXIF/GPS)
├── annotations_coco.json       # Standard COCO 1.0 object detection annotations
├── multimodal_pairs.jsonl      # 1 JSON object per image: visual + pair_id + engineering QA/QC reasoning + sensor JSON
├── dataset_summary.json        # Machine-readable audit stats & valuation summary
├── DATASHEET_ENTERPRISE_EN_ZH.md
├── LICENSE_COMMERCIAL_TERM_SHEET.md
└── sha256_manifest.json        # Complete SHA-256 integrity manifest
```

### Key `multimodal_pairs.jsonl` Fields
- `sample_id`: Stable sample identifier (`SD-00001` ...)
- `pair_id` / `pair_role` / `paired_image`: Explicit causal link between `before_defect` and `after_reinspection` frames
- `phase`, `trade`, `trade_en`, `weather`, `weather_en`: Standardized engineering taxonomy
- `labels`: Detected object classes in frame (bounding boxes in `annotations_coco.json`)
- `engineering_note` & `remediation_note`: Authentic supervisor inspection diagnosis and corrective action verification
- `edge_sensor`: Structured physical test / sensor telemetry (where applicable)

---

## 5. Non-Exclusive Licensing & Pricing Bands (v1 Batch & Full Scale)

| License Tier / 授權層級 | v1 Audited Batch (384 Images / 135 Pairs) | Full-Scale Expansion (5,000–10,000+ Images + Continuous Edge Feed) |
| --- | --- | --- |
| **Academic Research License (非商業學術授權)** | **US$1,562 – US$7,096** (約 NT$50,000 – NT$227,000) | Custom multi-year lab consortium grant / co-authored benchmark paper |
| **Commercial AI Training (Non-Exclusive 非獨家商業訓練授權)** | **US$6,246 – US$20,273** | **US$80,000 – US$350,000+** |
| **12-Month Exclusive Window (12 個月獨家窗口加價)** | **US$12,492 – US$50,682** | **US$200,000 – US$750,000+** |

> **Ownership Retention**: SitePulse Data Foundry retains full underlying copyright and licenses rights strictly on a non-exclusive basis (or time-bounded exclusive window). No redistribution or sub-licensing of raw images/annotations to third parties is permitted.

---

## 6. Contact & Next Steps
To request full-batch licensing, custom vertical slices (rebar/concrete/hydraulic/nighttime/edge-sensor feeds), or an academic research agreement, submit an inquiry at:
**https://sitepulse-foundry.cloud.run/datasets**
