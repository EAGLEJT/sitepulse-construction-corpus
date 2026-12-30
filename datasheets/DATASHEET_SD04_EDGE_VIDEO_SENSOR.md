# SitePulse Data Foundry — Enterprise Datasheet (SKU SD-04)
## Dataset: `SitePulse-EdgeVideo-Sensor-v2` (`v2.0.1`) — Commercial Master Release v2.0.1 (38 Audited Clips + 88 Sensor Series + 20 Epoch Photos)

- **Publisher**: SitePulse Data Foundry (Taiwan Civil, Hydraulic & Physical-AI Field Data)
- **Contact**: `alex@sitepulsefoundry.com` / `licensing@sitepulsefoundry.com`
- **Portal**: https://sitepulse-foundry.cloud.run/datasets
- **Audit Timestamp (UTC)**: `2026-12-29T19:59:53.512812+00:00`
- **License**: Non-Exclusive Commercial AI Training / Quarterly Stream Subscription / Academic Research

---

## 1. Executive Summary / 實體世界模型與水文感測核心價值

| Metric / 指標 | Value / 數值 | Embodied AI & Hydrology Significance / 訓練價值 |
| --- | --- | --- |
| **Audited Action Video Clips / 動作影片** | **38 clips (376.5s, 24fps H.264)** | Real heavy equipment, rebar shoring, concrete testing, river dredging & aerial levee surveys |
| **Audio & GPS Container Leaks / 音軌與定位外洩** | **0 / 38** | 100% transcoded with `-map_metadata -1 -an` and verified zero `soun`/`mp4a`/GPS atoms |
| **Structured Sensor Time-Series / 感測時序** | **88 series** | 5-min storm rainfall (up to 180 mm/hr), culvert stage/discharge (`m` & `cms`), multi-epoch RTK elevation |
| **Linked Multi-Epoch Site Photos / 多期實照** | **20 redacted JPEGs** | 0 EXIF/GPS & 0 QR codes verified via `zbarimg` |

---

## 2. Activity & Sensor Domain Coverage / 動作與感測領域分布

### Video Action Taxonomy
- `river_dredging_levee_ops`: **7** clips
- `concrete_pouring_vibration`: **6** clips
- `night_crane_hoisting`: **4** clips
- `rebar_cage_tying`: **4** clips
- `levee_aerial_survey`: **4** clips
- `expansion_joint_waterproofing`: **3** clips
- `sheet_piling_installation`: **3** clips
- `drainage_culvert_maintenance`: **3** clips
- `tetrapod_concrete_pouring`: **2** clips
- `excavator_earthwork`: **2** clips

### Structured Time-Series Sensor Domains
- `culvert_stage_discharge`: **32** time-series
- `urban_stormwater_rainfall`: **28** time-series
- `levee_bathymetry_rtk_elevation`: **28** time-series

---

## 3. Privacy, Provenance & Two-Stage Cloud Audit / 隱私與雙重覆核
- **Clean Taiwan Non-China Provenance**: 100% originally collected in Taiwan civil/hydraulic engineering workflows (NDA & critical-infrastructure sites excluded).
- **Two-Stage Cloud Frame Audit**: Every MP4 clip verified binary-clean for zero audio tracks and zero GPS metadata; 2 raw handheld/plate edge clips (`VID-V2-012`, `VID-V2-025`) removed during cloud frame-by-frame audit prior to v2.0.1 release.
- **Relative Coordinates & Time Only**: All 88 hydraulic/RTK time-series use relative timestamps (`t_min`) and local meter deltas (`local_dx_m`, `local_dy_m`) with zero absolute GPS coordinates or real calendar dates.

---

## 4. Licensing Bands (v2.0.1 Audited Batch & Quarterly Continuous Feed)

| License Tier | v2.0.1 Audited Batch (38 Clips + 88 Sensor Series + 20 Photos) | Quarterly Edge-AI Continuous Stream Subscription |
| --- | --- | --- |
| **Academic Research License** | **US$4,000 – US$16,800** | Custom multi-year hydrology / robotics lab partnership |
| **Commercial AI Training (Non-Exclusive)** | **US$16,000 – US$48,000** | **US$24,000 – US$90,000 / year** |
| **12-Month Exclusive Window** | **US$32,000 – US$120,000** | Custom exclusive vertical capture campaign |
