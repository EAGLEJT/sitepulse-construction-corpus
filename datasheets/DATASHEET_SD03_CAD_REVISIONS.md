# SitePulse Data Foundry — Enterprise Datasheet (SKU SD-03)
## Dataset: `SitePulse-CAD-Revisions-v2` (`v2.0.1`) — Commercial Master Release v2.0.1 (31 Audited CAD Revision Pairs)

- **Publisher**: SitePulse Data Foundry (Taiwan Civil, Structural & Hydraulic Engineering Intelligence)
- **Contact**: `alex@sitepulsefoundry.com` / `licensing@sitepulsefoundry.com`
- **Portal**: https://sitepulse-foundry.cloud.run/datasets
- **Audit Timestamp (UTC)**: `2026-12-29T19:10:14.405256+00:00`
- **License**: Non-Exclusive Commercial Training License / Optional 12-Month Exclusive Window / Academic Research License

---

## 1. Executive Summary / 核心商業與訓練價值

| Metric / 指標 | Value / 數值 | Why Frontier AI Labs Pay Premium / 核心稀缺性 |
| --- | --- | --- |
| **Matched CAD Revision Pairs / 圖說修訂配對** | **31 pairs (62 PDFs at 2800px)** | Authentic Before → After engineering drawing deltas rarely found on the public internet |
| **Verified Geometry Drawing Revisions / 實質圖面修改組** | **26 pairs** | Measured pixel diff 1.04%–19.60% (added crossbeams, safety cages, BOMs, dimensions) |
| **Zero-Deviation As-Built Controls / 零偏差竣工對照組** | **5 pairs** | Explicit negative controls (`has_visual_geometry_delta: false`) for contrastive VLM/diff training |
| **Linked Real-Site Verification Photos / 關聯現場實拍** | **60 redacted JPEGs** | Bridges 2D engineering drawings directly to 3D physical-world field verification |
| **Bilingual RFI & Change Reasoning / 雙語變更推理** | **31/31 (ZH-TW + Technical EN)** | Authentic PE-grade RFIs, review comments & design-change justifications |
| **Engineering Disciplines / 涵蓋工種** | **19 disciplines** | Structural steel/rebar/concrete, hydraulic/floodwall, waterproofing, MEP, geotech, drainage |

---

## 2. Engineering Discipline Coverage / 工程專業分布
- `steel_metalwork`: **5** pairs
- `structural_concrete`: **3** pairs
- `structural_steelwork`: **2** pairs
- `mep_electrical`: **2** pairs
- `structural_hydraulic`: **2** pairs
- `hydraulic_civil`: **2** pairs
- `civil_safety`: **2** pairs
- `structural_civil`: **2** pairs
- `architectural_civil`: **1** pairs
- `earthwork_geotech`: **1** pairs
- `structural_waterproofing`: **1** pairs
- `structural_rebar`: **1** pairs
- `civil_grading`: **1** pairs
- `hydraulic_mep`: **1** pairs
- `structural_geotech`: **1** pairs
- `hydraulic_geotech`: **1** pairs
- `structural_drainage`: **1** pairs
- `hydraulic_steelwork`: **1** pairs
- `pavement_civil`: **1** pairs

---

## 3. Forensic Privacy, IP & Zero-Leak Compliance Audit / 法遵與深度安全覆核

- **Clean Non-China Provenance**: 100% originally produced in Taiwan private civil/hydraulic engineering workflows. NDA-restricted projects, defense/critical-infrastructure sites, and street-level location maps excluded prior to staging.
- **Zero-Text-Layer Redacted CAD PDFs**: Verified **0 / 62** PDFs contain `/Font` objects or extractable text layers (`pdftotext` = 0 bytes). Every title block, owner agency name, contractor name, PE circular seal/signature, and TWD97 coordinate permanently blacked out before raster re-wrapping.
- **Zero QR Codes & Zero EXIF/GPS**: All **60** linked site verification photos passed automated `zbarimg` barcode/QR scanning (**0 readable QR codes**), JPEG EXIF/GPS inspection (**0 metadata leaks**), and visual face/plate/signboard redaction audit.
- **Zero Text PII**: Verified **0** sensitive entity/agency/person/phone/email/tax-ID hits across `cad_revisions.jsonl`.

---

## 4. Schema (`cad_revisions.jsonl`)
Each record links Before/After redacted CAD drawings, measured visual delta, bilingual RFI & design-change reasoning, and linked site verification photos:
- `revision_id`, `discipline`, `revision_type` (`geometry_drawing_revision` | `as_built_compliance_verification`)
- `has_visual_geometry_delta` (`bool`), `visual_delta_pct` (`float`)
- `files_before`, `files_after`, `linked_site_photos`
- `issue_or_rfi_zh`, `issue_or_rfi_en`, `design_change_summary_zh`, `design_change_summary_en`
- `title_block_redacted`, `zero_pdf_text_layer_verified`, `qr_and_exif_clean_verified`

---

## 5. Licensing Bands (v2.0.1 Audited Batch & Multi-Year Archive Expansion)

| License Tier | v2.0.1 Audited Batch (31 Pairs / 62 PDFs + 60 Photos) | Multi-Year Archive Expansion (200–500+ Pairs + Native DXF/IFC) |
| --- | --- | --- |
| **Academic Research License** | **US$6,500 – US$26,000** | Custom university consortium / benchmark co-authorship |
| **Commercial AI Training (Non-Exclusive)** | **US$26,000 – US$82,000** | **US$80,000 – US$350,000+** |
| **12-Month Exclusive Window** | **US$52,000 – US$205,000** | **US$200,000 – US$750,000+** |
