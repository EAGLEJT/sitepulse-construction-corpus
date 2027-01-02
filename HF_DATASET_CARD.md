---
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
  - structural-engineering
  - physical-ai
  - croissant
  - taiwan
  - safety-qaqc
  - cad-revision
size_categories:
  - 1K<n<10K
configs:
  - config_name: synthetic_preview
    data_files:
      - split: train
        path: schemas/examples/synthetic_samples.jsonl
---

# SitePulse Construction Multimodal Corpus (v2.3.0 · Hugging Face Dataset Card)

**Sovereign, non-web-scraped, rights-cleared multimodal civil, structural, and hydraulic construction engineering corpus captured in Taiwan** — published by **SitePulse — an [INLUX](https://sitepulsefoundry.com/) Data Foundry**, aligned with **MLCommons Croissant 1.1 + Responsible AI (RAI)** and **EU AI Act Article 10** provenance requirements.

## Modalities & Audited Inventory (`Release v2.0.1`)

| Config / SKU | Audited Volume | Signal & Benchmark Task |
| :--- | :--- | :--- |
| **`sd02_qaqc_multimodal`** (`SKU SD-01/02`) | **1,084** field photos · **401** causal Before/After pairs · **2,899** COCO boxes (**483** defect boxes) · **80** night/rain/typhoon frames | Civil defect localization (`mAP@0.50:0.95`), causal Before/After remediation closure accuracy, and false-pass safety hallucination benchmarking |
| **`sd03_cad_revisions`** (`SKU SD-03`) | **31** CAD revision pairs (**26** geometry revisions `1.04%–19.60%` pixel delta + **5** zero-delta controls) · **62** zero-`/Font` 2800px PDFs · **60** site photos | Drawing revision delta detection, pixel-delta regression, and bilingual PE-grade RFI grounding |
| **`sd04_edge_video_sensor`** (`SKU SD-04`) | **38** muted 24fps H.264 action clips (`376.5s`) · **102** relative-time hydraulic/RTK/instrument telemetry series | Embodied construction robotics action recognition & physical sensor fusion |

## Export Any Licensed Bundle to Apache Parquet / Hugging Face Datasets

```bash
# Optional: install pyarrow for native Snappy-compressed Parquet + embedded Image bytes
pip install pyarrow datasets

python3 tools/export_hf_parquet.py \
  --bundle /path/to/SitePulse-Construction-QAQC-v1-TEASER-24 \
  --out ./hf_sitepulse_qaqc \
  --format auto \
  --embed-images
```

## Quantitative VLM & Detection Evaluation Harness

```bash
python3 tools/eval_sitepulse_benchmark.py \
  --bundle /path/to/SitePulse-Construction-QAQC-v1-TEASER-24 \
  --predictions /path/to/your_model_predictions.json \
  --md-out scorecard.md
```

## Instant Self-Serve Checkout & Enterprise Licensing (`POLAR* INLUX`)

- **Academic / R&D Eval Pack (`$199`, 100 Gold Pairs)**: https://buy.polar.sh/polar_cl_ubA2wqYRxz1milM1eb2XcVF9L9aSKYLABStvJ0Qzfvr
- **Commercial Eval & SFT Seed Pack (`$790`, Full Clean Seed Corpus)**: https://buy.polar.sh/polar_cl_uNXxugDKWrMOWl7d5UfI6NzbfyrAuQlRZcNKn1MQOqi
- **Enterprise / Frontier Labs / Custom PO**: `alex@sitepulsefoundry.com` · `licensing@sitepulsefoundry.com`
