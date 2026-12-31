# SitePulse Construction Multimodal Corpus (v2.0.1 Audited)

**Official Datasheets, COCO/JSONL Schemas, Synthetic Loader Examples, and Independent Forensic Compliance Verifier** for the **SitePulse Data Foundry** physical-world civil, structural, and hydraulic engineering corpus.

> **Live Specimen Portal & Evaluation Teaser Requests:** **[https://sitepulse-foundry.cloud.run/datasets](https://sitepulse-foundry.cloud.run/datasets)**
> - **Enterprise / Frontier AI Labs / Data Brokers:** `alex@sitepulsefoundry.com`
> - **Universities / Academic Research / Benchmark Co-Authorship:** `licensing@sitepulsefoundry.com`

---

## Audited Corpus Ledger (`Release v2.0.1`)

All assets are originally captured inside private civil, structural, and hydraulic engineering supervision workflows in **Taiwan** — providing a **sovereign, non-China, rights-cleared IP provenance chain** (zero web scraping, full file-level SHA-256 chain of custody, EU AI Act Article 10 provenance ready).

| Modality / SKU | Audited Volume | Differentiated Signal for VLMs & Physical AI | Datasheet |
| :--- | :--- | :--- | :--- |
| **SKU SD-01 / SD-02**<br>Multimodal QA/QC Before/After | **1,084** field photos<br>**401** Before/After pairs (802 frames)<br>**2,899** COCO boxes (**483** defect boxes) | Verified **Defect → Field Remediation → Reinspection Pass** causal visual pairs across 19 classes (concrete honeycombing, cracking, water seepage, exposed rebar, formwork defects, safety hazards) + **80** night/rain/typhoon frames + bilingual ZH/EN supervisor reasoning notes | [SD-01/02 v1](./datasheets/DATASHEET_SD01_SD02_V1.md)<br>[SD-02 Batch 2 (1K+)](./datasheets/DATASHEET_SD02_BATCH2_1K.md) |
| **SKU SD-03**<br>CAD Revision Deltas & RFI | **31** CAD revision pairs<br>**62** rasterized 2800px PDFs<br>**60** linked site verification photos | **26** substantive geometry drawing revisions (`1.04%–19.60%` measured pixel delta) + **5** zero-deviation as-built control pairs across 19 engineering disciplines, paired 1:1 with bilingual PE-grade RFI & change rationales | [SD-03 CAD Datasheet](./datasheets/DATASHEET_SD03_CAD_REVISIONS.md) |
| **SKU SD-04**<br>Edge Action Video & Telemetry | **38** muted H.264 clips (**376.5s**)<br>**102** telemetry/instrument series<br>**20** multi-epoch site/aerial frames | 24fps civil/hydraulic heavy-equipment & inspection videos paired with **88** relative-time rainfall/culvert-discharge/RTK elevation time-series + **14** physical test instrument records (Eddy-Current DFT coating, riverbank tiltmeter, British Pendulum skid tester) | [SD-04 Video & Sensor Datasheet](./datasheets/DATASHEET_SD04_EDGE_VIDEO_SENSOR.md) |
| **Combined Flagship Total** | **1,164** audited real-world site photos · **401** QA/QC pairs · **31** CAD pairs · **38** action clips · **102** telemetry series | Multi-modal physical-world engineering benchmark scalable to **5,000–10,000+** historical archives & continuous edge-AI streams | [Portal →](https://sitepulse-foundry.cloud.run/datasets) |

---

## Independent Forensic Compliance Guarantees

Every commercial Master Pack and buyer Evaluation Teaser Pack is machine-audited and visually inspected prior to release:

- **0 EXIF / 0 GPS Metadata** — All JPEG APP1/EXIF and MP4 GPS atoms stripped and binary-verified.
- **0 PII / 0 QR Codes** — Multi-pass visual redaction (faces, license plates, vests, helmets, site signboards, QR codes verified with `zbarimg` + 2x2 tiled OCR).
- **0 `/Font` PDF Text Layers** — All CAD revision PDFs are permanently redacted over title blocks & PE seals and rasterized with zero recoverable text layers.
- **0 Audio Tracks** — All MP4 action clips are 100% muted (zero voice/ambient audio PII).
- **100% SHA-256 Chain of Custody** — Every released file is hashed and verifiable using our open-source tool below.

---

## Independent Buyer Verification Tool (`tools/verify_release.py`)

Any data team or academic reviewer evaluating a **SitePulse Evaluation Teaser Pack** or **Master Release** can independently audit the archive with zero third-party dependencies (Python 3.10+ standard library only):

```bash
python3 tools/verify_release.py /path/to/extracted_sitepulse_bundle
```

What it verifies automatically:
1. **SHA-256 integrity** against `manifest_sha256.json` or `SHA256SUMS.txt` (if present).
2. **Binary JPEG EXIF/GPS scan** confirming `0` EXIF/APP1/GPS segments across all `.jpg`/`.jpeg` files.
3. **Binary PDF `/Font` scan** confirming `0` hidden text layers across all `.pdf` CAD sheets.
4. **JSONL parse & PII leak scan** confirming valid JSON objects with zero raw phone numbers, email addresses, or unredacted WGS84 coordinate strings.

Run the verifier and dataloader unit test suites:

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

**Licensing Options**:
- **Commercial Non-Exclusive AI Training License** (individual SKU or full tri-modality bundle; optional 12-month category exclusive window).
- **University / Academic Non-Commercial Research License** (Taiwan NSTC / small-procurement friendly tiers, formal invoice & license agreement, and benchmark paper co-authorship welcome).

Request Evaluation Teaser Packs or licensing terms via **[https://sitepulse-foundry.cloud.run/datasets](https://sitepulse-foundry.cloud.run/datasets)** or email `alex@sitepulsefoundry.com` / `licensing@sitepulsefoundry.com`.

---

## Citation

If you reference the SitePulse Construction Multimodal Corpus schema or benchmark in academic work, please see [`CITATION.bib`](./CITATION.bib).

## License & IP Notice

- Code, JSON Schemas, synthetic examples, and documentation in this repository are released under the **MIT License** ([`LICENSE`](./LICENSE)).
- **No raw site photographs, CAD drawings, videos, or proprietary sensor recordings are hosted in this public repository.** All SitePulse dataset media and annotations remain the sole intellectual property of **SitePulse Data Foundry** and require an executed Evaluation or Commercial/Academic License Agreement.
