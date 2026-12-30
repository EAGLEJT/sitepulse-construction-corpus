# Datasheet: SitePulse-QAQC-Batch2-v2 (SKU SD-02, v2.0.0)

- **Generated**: 2026-12-29T19:38:10.142622+00:00
- **New Images (0% overlap with v1)**: 700 high-resolution site photos (<=1920px, 0 EXIF/GPS)
- **New Causal Before/After Pairs**: 266 pairs (532 paired images) + 168 scarce high-margin trade inspections
- **Cumulative Corpus (v1 + Batch 2)**: **1084 images** & **401 Before/After QA/QC pairs** (exceeding the 1,000+ image / 400+ pair production benchmark)
- **Trades**: `{"structural_rebar": 78, "steel_metalwork": 84, "pavement_civil": 52, "site_general_qaqc": 196, "occupational_safety": 98, "hydraulic_drainage": 42, "structural_concrete": 62, "earthwork_geotech": 40, "waterproofing": 48}`
- **Weather / Lighting**: `{"daylight": 678, "night": 22}`
- **Bounding Boxes**: 2238 total (483 localized defect boxes across 8 v2 civil defect classes + worker/PPE/machinery COCO annotations)
- **Bilingual Annotations**: Traditional Chinese + Domain-Verified Technical English (`engineering_note_en`, `remediation_note_en`)

## Privacy, IP & Compliance Redaction
- 100% non-NDA, non-critical-infrastructure civil/hydraulic/structural construction QA/QC archives.
- Multi-layer visual redaction: YOLOv8m + multi-scale YuNet + skin-band profile fallback + zoomed vehicle/helmet/vest RapidOCR + **2x2 tiled high-res OCR second-pass sweep** + smart cluster merging.
- Every JPEG saved clean with **zero EXIF / zero GPS metadata** and verified via binary APP1/GPS scanner.
- All text fields strictly scrubbed of real agencies, contractors, addresses, landmarks, phone numbers, and residual raw date strings (`audit_text_for_leaks` = 0 hits).

## Estimated Licensing Bands (USD)
- **Academic Research License**: $15,942 – $55,419
- **Commercial Non-Exclusive AI Training License**: $63,770 – $158,340
- **12-Month Exclusive Window License**: $127,540 – $395,850
