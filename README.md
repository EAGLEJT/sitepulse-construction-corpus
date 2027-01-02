# SitePulse Construction Multimodal Corpus (v2.4.0 Audited · MLCommons Croissant 1.1 + RAI · Bilingual Truth Gate v4.0)

[![SitePulse Corpus CI](https://github.com/EAGLEJT/sitepulse-construction-corpus/actions/workflows/ci.yml/badge.svg)](https://github.com/EAGLEJT/sitepulse-construction-corpus/actions/workflows/ci.yml)
[![Frontier Peer Radar](https://github.com/EAGLEJT/sitepulse-construction-corpus/actions/workflows/frontier-copy-radar.yml/badge.svg)](https://github.com/EAGLEJT/sitepulse-construction-corpus/actions/workflows/frontier-copy-radar.yml)
[![MLCommons Croissant 1.1 + RAI](https://img.shields.io/badge/MLCommons%20Croissant-1.1%20%2B%20RAI-10b981)](./croissant.json)
[![Hugging Face Dataset Card](https://img.shields.io/badge/Hugging%20Face-Parquet%20%26%20YAML%20Card-fbbf24)](./HF_DATASET_CARD.md)
[![EU AI Act Art. 10](https://img.shields.io/badge/EU%20AI%20Act%20Art.%2010-Provenance%20Ready-38bdf8)](./COMPLIANCE_ATTESTATION.md)
[![Instant Self-Serve Polar Checkout](https://img.shields.io/badge/Self--Serve%20Packs-%24199%20Academic%20%7C%20%24790%20Commercial-e2b86b)](https://starter.sitepulsefoundry.com/)

**Official MLCommons Croissant 1.1 + Responsible AI Metadata ([`croissant.json`](./croissant.json)), Quantitative VLM & COCO Eval Harness ([`tools/eval_sitepulse_benchmark.py`](./tools/eval_sitepulse_benchmark.py)), Bilingual Copy & Data Truth Gate v4.0 ([`tools/bilingual_copy_gate.py`](./tools/bilingual_copy_gate.py)) + 60-Item Frozen Bilingual Eval Suite ([`schemas/benchmarks/bilingual_copy_eval_v1.jsonl`](./schemas/benchmarks/bilingual_copy_eval_v1.jsonl)), Weekly Frontier Peer Radar ([`tools/frontier_peer_scanner.py`](./tools/frontier_peer_scanner.py)), Hugging Face Datasets / Apache Parquet Exporter ([`tools/export_hf_parquet.py`](./tools/export_hf_parquet.py) + [`HF_DATASET_CARD.md`](./HF_DATASET_CARD.md)), Zero-Download Visual Inspection Plates, Datasheets, PyTorch-Compatible Dataloaders, Two-Stage Forensic Compliance Attestation ([`COMPLIANCE_ATTESTATION.md`](./COMPLIANCE_ATTESTATION.md)), and Commercial/Subscription License Terms ([`COMMERCIAL_LICENSE_TERMS.md`](./COMMERCIAL_LICENSE_TERMS.md))** for **SitePulse (an [INLUX](https://sitepulsefoundry.com/) Data Foundry)** physical-world civil, structural, and hydraulic engineering corpus.

> **Live Specimen Portal:** **[https://sitepulsefoundry.com/](https://sitepulsefoundry.com/)** (`https://sitepulse-foundry.cloud.run/datasets`)
> **Instant Self-Serve Polar Checkout (`POLAR* INLUX`, global card + automated invoice):**
> - **Academic / R&D Eval Pack (`$199`, 100 Gold Pairs):** **[Buy Now via Polar →](https://buy.polar.sh/polar_cl_ubA2wqYRxz1milM1eb2XcVF9L9aSKYLABStvJ0Qzfvr)**
> - **Commercial Eval & SFT Seed Pack (`$790`, Full Clean Seed Corpus):** **[Buy Now via Polar →](https://buy.polar.sh/polar_cl_uNXxugDKWrMOWl7d5UfI6NzbfyrAuQlRZcNKn1MQOqi)**
> - **Enterprise / Frontier AI Labs / Custom PO:** `alex@sitepulsefoundry.com` · **Universities / Benchmark Co-Authorship:** `licensing@sitepulsefoundry.com`

---

## Zero-Download Visual Sample Inspection (Forensically Audited)

Inspect real redacted specimens from all 3 modalities directly in your browser before downloading any archive (100% Stage-1 binary + Stage-2 human-visual verified: `0` EXIF/GPS, `0` `/Font` PDF layers, `0` audio streams, `0` unblurred faces/plates/seals):

### 1. QA/QC Causal Before/After Closure Pair + COCO Boxes (`SKU SD-01/02`)
![SitePulse QA/QC Before After COCO Preview](./assets/preview_qaqc_before_after_coco.png)

### 2. Zero-`/Font` Rasterized CAD Structural Revision Delta (`SKU SD-03`)
![SitePulse Zero-Font CAD Revision Preview](./assets/preview_cad_zero_font_diff.png)

### 3. Muted H.264 1080p Edge Robotics & Site Action Strip (`SKU SD-04`)
![SitePulse Edge Video Temporal Strip Preview](./assets/preview_edge_video_keyframes.png)

---

## 30-Second Researcher Quickstart, Quantitative Eval Harness, Bilingual Truth Gate v4.0 & HF Parquet Export

Verify our **MLCommons Croissant 1.1 + RAI** manifest, audit bilingual annotation quality (`0` CJK-in-EN leaks, `0` Simplified Chinese, `0` OCR garble, `0` real street PII, `>=90/100` craft score), benchmark any VLM/detector (`mAP@0.50:0.95`, Before/After causal closure accuracy, safety-critical **False-Pass Hallucination Rate**, and CAD revision delta MAE), or export any licensed bundle into **Hugging Face Datasets / Apache Parquet** in seconds:

```bash
git clone https://github.com/EAGLEJT/sitepulse-construction-corpus.git
cd sitepulse-construction-corpus

# 1. Validate Croissant 1.1 + synthetic schema + forensic verifier
python3 tools/benchmark_quickstart.py

# 2. Enforce Bilingual Copy & Data Truth Gate v4.0 on any JSONL annotation file or commercial doc
python3 tools/bilingual_copy_gate.py README.md --lang en
python3 tools/frontier_peer_scanner.py --offline --md-out copy_gate_report.md

# 3. Score any VLM / YOLO / RT-DETR model predictions (or run --oracle / --null-baseline sanity bounds)
python3 tools/eval_sitepulse_benchmark.py --bundle /path/to/SitePulse-Construction-QAQC-v1-TEASER-24 --oracle --md-out scorecard.md

# 4. Export any Teaser or Master bundle to Hugging Face Datasets (native Snappy Parquet when pyarrow installed, JSONL + Arrow schema fallback)
python3 tools/export_hf_parquet.py --bundle /path/to/SitePulse-Construction-QAQC-v1-TEASER-24 --out ./hf_sitepulse_qaqc --format auto
```

---

## Audited Corpus Ledger (`Release v2.0.1` · Croissant Manifest `v2.3.0`)

All assets are originally captured inside private civil, structural, and hydraulic engineering supervision workflows in **Taiwan** — providing a **sovereign, non-China, rights-cleared IP provenance chain** (zero web scraping, full file-level SHA-256 chain of custody, EU AI Act Article 10 provenance ready).

| Modality / SKU | Audited Volume | Differentiated Signal for VLMs & Physical AI | Datasheet |
| :--- | :--- | :--- | :--- |
| **SKU SD-01 / SD-02**<br>Multimodal QA/QC Before/After | **1,084** field photos<br>**401** Before/After pairs (802 frames)<br>**2,899** COCO boxes (**483** defect boxes) | Verified **Defect → Field Remediation → Reinspection Pass** causal visual pairs across 19 classes (concrete honeycombing, cracking, water seepage, exposed rebar, formwork defects, safety hazards) + **80** night/rain/typhoon frames + bilingual ZH/EN supervisor reasoning notes | [SD-01/02 v1](./datasheets/DATASHEET_SD01_SD02_V1.md)<br>[SD-02 Batch 2 (1K+)](./datasheets/DATASHEET_SD02_BATCH2_1K.md) |
| **SKU SD-03**<br>CAD Revision Deltas & RFI | **31** CAD revision pairs<br>**62** rasterized 2800px PDFs<br>**60** linked site verification photos | **26** substantive geometry drawing revisions (`1.04%–19.60%` measured pixel delta) + **5** zero-deviation as-built control pairs across 19 engineering disciplines, paired 1:1 with bilingual PE-grade RFI & change rationales | [SD-03 CAD Datasheet](./datasheets/DATASHEET_SD03_CAD_REVISIONS.md) |
| **SKU SD-04**<br>Edge Action Video & Telemetry | **38** muted H.264 clips (**376.5s**)<br>**102** telemetry/instrument series<br>**20** multi-epoch site/aerial frames | 24fps civil/hydraulic heavy-equipment & inspection videos paired with **88** relative-time rainfall/culvert-discharge/RTK elevation time-series + **14** physical test instrument records (Eddy-Current DFT coating, riverbank tiltmeter, British Pendulum skid tester) | [SD-04 Video & Sensor Datasheet](./datasheets/DATASHEET_SD04_EDGE_VIDEO_SENSOR.md) |
| **Combined Flagship Total** | **1,164** audited real-world site photos · **401** QA/QC pairs · **31** CAD pairs · **38** action clips · **102** telemetry series | Multi-modal physical-world engineering benchmark scalable to **5,000–10,000+** historical archives & continuous edge-AI streams | [Portal →](https://sitepulse-foundry.cloud.run/datasets) |

---

## Independent Forensic Compliance Guarantees ([Full Attestation →](./COMPLIANCE_ATTESTATION.md))

Every commercial Master Pack and buyer Evaluation Teaser Pack must pass our **2-stage binary + visual forensic release gate** prior to release:

- **0 EXIF / 0 GPS Metadata** — All JPEG APP1/EXIF and MP4 GPS atoms stripped and binary-verified.
- **0 PII / 0 QR Codes** — Multi-pass visual redaction (faces, license plates, vests, helmets, site signboards, QR codes verified with `zbarimg` + 2x2 tiled OCR).
- **0 `/Font` PDF Text Layers** — All CAD revision PDFs are permanently redacted over title blocks & PE seals and rasterized with zero recoverable text layers.
- **0 Audio Tracks** — All MP4 action clips are 100% muted (zero voice/ambient audio PII).
- **0 Pricing Sheets / 0 Municipal Watermarks** — Stage-2 visual review automatically quarantines any change-order pricing table, drawing index, or watermarked municipal topo map before shipping.
- **100% SHA-256 Chain of Custody** — Every released file is hashed and verifiable using our open-source tool below.

---

## Independent Buyer Verification Tool (`tools/verify_release.py`)

Any data team or academic reviewer evaluating a **SitePulse Evaluation Teaser Pack** or **Master Release** can independently audit the archive with zero third-party dependencies (Python 3.10+ standard library only):

```bash
python3 tools/verify_release.py /path/to/extracted_sitepulse_bundle
python3 tools/validate_croissant.py croissant.json
```

What it verifies automatically:
1. **SHA-256 integrity** against `manifest_sha256.json` or `SHA256SUMS.txt` (if present).
2. **Binary JPEG EXIF/GPS scan** confirming `0` EXIF/APP1/GPS segments across all `.jpg`/`.jpeg` files.
3. **Binary PDF `/Font` scan** confirming `0` hidden text layers across all `.pdf` CAD sheets.
4. **JSONL parse & PII leak scan** confirming valid JSON objects with zero raw phone numbers, email addresses, or unredacted WGS84 coordinate strings.

Run the verifier, Croissant 1.1 validator, and dataloader unit test suites:

```bash
python3 -m unittest discover -s tests -v
```

### Quick-Start PyTorch-Compatible Dataloaders (`loaders/sitepulse_loader.py`)

Zero external dependencies (`__len__` / `__getitem__` compatible with `torch.utils.data.DataLoader`):

```python
from loaders import SitePulseQAQCLoader, SitePulseCADLoader, SitePulseEdgeVideoSensorLoader

qaqc = SitePulseQAQCLoader("/path/to/SitePulse-Construction-QAQC-v1-TEASER-24")
pairs = qaqc.iter_pairs()          # Matched Before/After defect -> remediation pairs + COCO boxes

cad = SitePulseCADLoader("/path/to/SitePulse-CAD-Revisions-v2-TEASER-5PAIRS", only_geometry_revisions=True)
vid = SitePulseEdgeVideoSensorLoader("/path/to/SitePulse-EdgeVideo-Sensor-v2-TEASER")
```

---

## Schemas & Synthetic Examples

- [`schemas/qaqc_multimodal_record.schema.json`](./schemas/qaqc_multimodal_record.schema.json) — Schema for `SKU SD-01/02` multimodal QA/QC JSONL records
- [`schemas/cad_revision_record.schema.json`](./schemas/cad_revision_record.schema.json) — Schema for `SKU SD-03` CAD drawing revision pairs & RFIs
- [`schemas/edge_video_sensor_record.schema.json`](./schemas/edge_video_sensor_record.schema.json) — Schema for `SKU SD-04` muted action clips & relative-time telemetry series
- [`schemas/examples/synthetic_samples.jsonl`](./schemas/examples/synthetic_samples.jsonl) — 3 synthetic mock records for testing dataloaders prior to requesting a Teaser Pack

---

## Evaluation Teaser Packs & Licensing

Three visually audited **Evaluation Teaser Packs** (evaluation-only, non-training terms) are ready for immediate inspection:
1. **QA/QC Teaser (`SD-01/02`)**: 24 real-world site photos (9 complete Before/After pairs + 3 rare night/typhoon frames + 3 instrument test records) + COCO JSON + JSONL.
2. **CAD Revision Teaser (`SD-03`)**: 5 complete CAD revision pairs (10 zero-text PDFs) + linked site photos + bilingual PE-grade RFI JSONL.
3. **Edge Video & Sensor Teaser (`SD-04`)**: 4 muted H.264 action clips + 12 relative-time hydraulic/RTK telemetry series.

**Licensing & Self-Serve Options**:
- **Instant Self-Serve Polar Checkout ([starter.sitepulsefoundry.com](https://starter.sitepulsefoundry.com/))**:
  - **Academic / R&D Eval Pack (`$199`, 100 Gold Pairs)**: [Instant Polar Checkout →](https://buy.polar.sh/polar_cl_ubA2wqYRxz1milM1eb2XcVF9L9aSKYLABStvJ0Qzfvr)
  - **Commercial Eval & SFT Seed Pack (`$790`, Full Clean Seed Corpus)**: [Instant Polar Checkout →](https://buy.polar.sh/polar_cl_uNXxugDKWrMOWl7d5UfI6NzbfyrAuQlRZcNKn1MQOqi)
  - Global card checkout & automated VAT/commercial invoice via Polar MoR (`POLAR* INLUX`).
- **Commercial Non-Exclusive AI Training License**: Individual SKU or full tri-modality Master bundle (`1,164` audited frames, `401` QA/QC pairs, `31` CAD pairs, `38` action clips, `102` telemetry series); optional 12-month category exclusive window.
- **University / Academic Non-Commercial Research License**: Taiwan NSTC / small-procurement friendly tiers, formal invoice & license agreement, and benchmark paper co-authorship welcome.

**In-Production Batch 3 Expansion (`v3.0`, Zero-Overlap SHA-256 Verified)**:
- **`SD-03` CAD Scaling (`+40–60` pairs → `70–90` total)**: Substantive geometry revisions (`≥1.0%` pixel delta) + 0 `/Font` PDFs + bilingual PE-grade RFIs.
- **`SD-02` QA/QC Scaling (`+1,200–1,500` frames → `2,500+` total)**: `+500` Before/After pairs, `+1,500` defect bounding boxes (`2,000+` total), `+80–150` physical instrument readings, `+150–250` night/rain/typhoon frames, and 4-stage bilingual VLM Chain-of-Thought reasoning.
- **New `SD-05` Agentic Construction Workflow Corpus (`200–500` redacted docs)**: Structured bilingual JSONL extracted from QC checklists, NCR/CAR remediation logs, and material test reports.
- **`SD-04` Temporal Action Video Scaling (`+40–60` muted 24fps clips → `80–100+` total)**: Upgraded with frame-accurate `action_segments` and `camera_view` labels.

Request free Evaluation Teaser Packs, reserve Batch 3 early access, or negotiate enterprise licensing via **[https://sitepulsefoundry.com/](https://sitepulsefoundry.com/)** or email `alex@sitepulsefoundry.com` / `licensing@sitepulsefoundry.com`.

---

## Citation

If you reference the SitePulse Construction Multimodal Corpus schema or benchmark in academic work, please see [`CITATION.bib`](./CITATION.bib).

## License & IP Notice

- Code, JSON Schemas, synthetic examples, and documentation in this repository are released under the **MIT License** ([`LICENSE`](./LICENSE)).
- Only 3 low-resolution, annotated, forensically redacted visual inspection plates (`assets/preview_*.png`) are embedded for browser preview. **No raw high-resolution site photographs, CAD drawings, videos, or proprietary sensor archives are hosted in this public repository.** All SitePulse dataset media and annotations remain the sole intellectual property of **SitePulse — an INLUX Data Foundry** and require an executed Evaluation or Commercial/Academic License Agreement.
