# SitePulse Two-Stage Forensic Compliance & EU AI Act Article 10 Attestation

**Issuer:** SitePulse — an INLUX Data Foundry (`https://sitepulsefoundry.com/`)
**Applicable Audited Inventory:** Release `v2.0.1` (`SKU SD-01 / SD-02`, `SKU SD-03`, `SKU SD-04`)
**Compliance Contact:** `licensing@sitepulsefoundry.com` / `alex@sitepulsefoundry.com`

---

## 1. Provenance & Sovereign IP Chain of Custody

1. **Zero Web Scraping:** Every photograph, CAD drawing revision pair, video clip, and physical instrument log in SitePulse audited releases originates from private civil, structural, and hydraulic engineering supervision workflows in **Taiwan** — never scraped from public web crawls, social media, or unlicensed stock archives.
2. **File-Level SHA-256 Chain of Custody:** Every released Evaluation Teaser Pack and Master Bundle ships with `sha256_manifest.json` verified across all historical releases (`0%` cross-batch duplicate overlap).
3. **EU AI Act Article 10 Governance Alignment:** Machine-readable provenance, preprocessing protocols, bias/domain scope disclosures, and Responsible AI (RAI) fields are published in [`croissant.json`](./croissant.json) following the **MLCommons Croissant 1.1** specification (mandated by NeurIPS 2026 Datasets & Benchmarks).

---

## 2. Mandatory Two-Stage Release Gate (Why We Quarantine Unclean Batches)

Every batch produced by our local edge pipeline **must pass both stages** before any commercial or academic buyer ever sees it. Batches that fail even a single visual or semantic check are **automatically quarantined (`compliance_rejected`)** and never shipped:

| Stage | Verification Controls | Hard Release Threshold |
| :--- | :--- | :--- |
| **Stage 1: Automated Binary Forensics** | JPEG APP1/EXIF/GPS parser; MP4 audio track & GPS atom probe; PDF `/Font` text-layer scanner; `zbarimg` + 2x2 tiled QR/OCR detector; cross-batch SHA-256 deduplicator | **0 EXIF/GPS · 0 audio tracks · 0 `/Font` PDFs · 0 QR codes · 0% duplicates** |
| **Stage 2: Visual & Semantic Legal Review** | Full visual inspection of rendered CAD sheets, site photos, and annotation JSONL for contract pricing/change-order budget tables, drawing-index cover pages, government/municipal watermarked topo maps, unredacted seals/faces/plates, and VLM caption repetition loops | **0 pricing/NDA sheets · 0 municipal watermarks · 0 unredacted PII · 0 caption loops** |

---

## 3. Independent Buyer Self-Audit (Zero Trust Required)

Buyers do not need to take our word on faith. Every delivered bundle can be independently audited locally in under 10 seconds with zero third-party packages:

```bash
python3 tools/verify_release.py /path/to/extracted_sitepulse_bundle
python3 tools/validate_croissant.py croissant.json
python3 tools/benchmark_quickstart.py --bundle /path/to/extracted_sitepulse_bundle
```
