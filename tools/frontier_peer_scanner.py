#!/usr/bin/env python3
"""
SitePulse by INLUX — Frontier Peer Copy & Positioning Radar (v1.0)
==================================================================
Periodically scans global frontier peers across AEC AI, Enterprise Data
Foundries, and Developer Tools to track positioning, proof artifacts,
and copy standards, then benchmarks our own repository assets against
Bilingual Copy & Data Truth Gate v4.0.

Zero external dependencies (Python 3.10+ stdlib only).
Designed for weekly GitHub Actions automation and Taiji Hub v4.1 sync.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from bilingual_copy_gate import audit_markdown  # noqa: E402

FRONTIER_PEERS: List[Dict[str, str]] = [
    {
        "id": "scale_ai",
        "name": "Scale AI Data Engine",
        "track": "E3_DATA_FOUNDRY",
        "url": "https://scale.com/",
        "benchmark_focus": "Enterprise provenance, quantitative eval proof, RLHF/VLM SLA framing",
    },
    {
        "id": "encord",
        "name": "Encord Multimodal Data",
        "track": "E3_DATA_FOUNDRY",
        "url": "https://encord.com/",
        "benchmark_focus": "Physical AI & multimodal curation workflows, zero-slop technical copy",
    },
    {
        "id": "roboflow",
        "name": "Roboflow Vision Platform",
        "track": "E3_DATA_FOUNDRY",
        "url": "https://roboflow.com/",
        "benchmark_focus": "Instant visual inspection, frictionless developer quickstart, dataset trust",
    },
    {
        "id": "oneclicklca",
        "name": "One Click LCA",
        "track": "E1_CIVESG",
        "url": "https://oneclicklca.com/",
        "benchmark_focus": "Carbon/EPD authority, regulatory compliance specificity",
    },
    {
        "id": "clearcalcs",
        "name": "ClearCalcs",
        "track": "E2_CIVCALC",
        "url": "https://clearcalcs.com/",
        "benchmark_focus": "PE-grade engineering credibility, concrete code citations",
    },
    {
        "id": "linear",
        "name": "Linear",
        "track": "E4_DEVTOOL_CRAFT",
        "url": "https://linear.app/",
        "benchmark_focus": "Ultra-concise, zero-fluff product craft & headline precision",
    },
    {
        "id": "resend",
        "name": "Resend",
        "track": "E4_DEVTOOL_CRAFT",
        "url": "https://resend.com/",
        "benchmark_focus": "Developer-first clarity, immediate code-before-marketing structure",
    },
]

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
META_DESC_RE = re.compile(
    r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
    re.IGNORECASE | re.DOTALL,
)
H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")


def _clean(raw: str) -> str:
    txt = TAG_RE.sub(" ", raw or "")
    txt = html.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def probe_peer(peer: Dict[str, str], timeout: int = 12) -> Dict[str, Any]:
    req = urllib.request.Request(
        peer["url"],
        headers={"User-Agent": "SitePulse-FrontierRadar/1.0 (+https://sitepulsefoundry.com)"},
    )
    out: Dict[str, Any] = {
        "id": peer["id"],
        "name": peer["name"],
        "track": peer["track"],
        "url": peer["url"],
        "benchmark_focus": peer["benchmark_focus"],
        "reachable": False,
        "http_status": 0,
        "title": "",
        "meta_description": "",
        "h1": "",
    }
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            out["reachable"] = True
            out["http_status"] = getattr(resp, "status", 200)
            body = resp.read(250_000).decode("utf-8", errors="replace")
            tm = TITLE_RE.search(body)
            dm = META_DESC_RE.search(body)
            hm = H1_RE.search(body)
            out["title"] = _clean(tm.group(1))[:160] if tm else ""
            out["meta_description"] = _clean(dm.group(1))[:260] if dm else ""
            out["h1"] = _clean(hm.group(1))[:160] if hm else ""
    except urllib.error.HTTPError as e:
        out["http_status"] = e.code
        out["error"] = f"HTTP {e.code}"
    except Exception as e:
        out["error"] = str(e)[:120]
    return out


def audit_repo_copy() -> List[Dict[str, Any]]:
    targets = [
        (REPO_ROOT / "README.md", "en"),
        (REPO_ROOT / "HF_DATASET_CARD.md", "en"),
        (REPO_ROOT / "COMMERCIAL_LICENSE_TERMS.md", "en"),
        (REPO_ROOT / "COMPLIANCE_ATTESTATION.md", "en"),
    ]
    for ds in sorted((REPO_ROOT / "datasheets").glob("*.md")):
        targets.append((ds, "bilingual"))

    audits = []
    for p, lang in targets:
        if p.exists():
            res = audit_markdown(p, lang=lang, min_score=90.0)
            res["rel_path"] = str(p.relative_to(REPO_ROOT))
            audits.append(res)
    return audits


def main() -> int:
    ap = argparse.ArgumentParser(description="SitePulse Frontier Peer Copy & Positioning Radar")
    ap.add_argument("--offline", action="store_true", help="Skip live HTTP probes (audit local repo copy only)")
    ap.add_argument("--json-out", help="Write JSON scan report to path")
    ap.add_argument("--md-out", help="Write Markdown executive summary to path")
    args = ap.parse_args()

    now = dt.datetime.now(dt.timezone.utc).isoformat()
    peers = [] if args.offline else [probe_peer(p) for p in FRONTIER_PEERS]
    repo_audits = audit_repo_copy()

    avg_score = round(sum(a["craft_score"] for a in repo_audits) / max(len(repo_audits), 1), 1)
    all_passed = all(a["passed"] for a in repo_audits)
    reachable_cnt = sum(1 for p in peers if p.get("reachable"))

    report = {
        "schema": "sitepulse-frontier-copy-radar/1.0",
        "scanned_at_utc": now,
        "peer_scan": {
            "total": len(peers),
            "reachable": reachable_cnt,
            "peers": peers,
        },
        "own_copy_gate": {
            "files_audited": len(repo_audits),
            "avg_craft_score": avg_score,
            "all_passed": all_passed,
            "results": repo_audits,
        },
    }

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.md_out:
        lines = [
            "# SitePulse Frontier Peer & Copy Quality Radar",
            f"- Scanned (UTC): `{now}`",
            f"- Own Copy Gate v4.0 Average Score: **{avg_score}/100** (`{'PASS' if all_passed else 'ACTION_REQUIRED'}`)",
            f"- Frontier Peers Reachable: **{reachable_cnt}/{len(peers)}**",
            "",
            "## Own Commercial Copy Audit",
            "| File | Mode | Craft Score | Hard Violations | Warnings | Verdict |",
            "| :--- | :--- | :---: | :---: | :---: | :---: |",
        ]
        for a in repo_audits:
            lines.append(
                f"| `{a['rel_path']}` | `{a['mode']}` | **{a['craft_score']}** | {a['total_hard_violations']} | {a['total_warnings']} | `{a['verdict']}` |"
            )
        if peers:
            lines.extend([
                "",
                "## Frontier Peer Signals",
                "| Peer | Track | HTTP | H1 / Title Signal |",
                "| :--- | :--- | :---: | :--- |",
            ])
            for p in peers:
                sig = (p.get("h1") or p.get("title") or p.get("error") or "-").replace("|", "/")
                lines.append(f"| **{p['name']}** | `{p['track']}` | `{p['http_status']}` | {sig[:120]} |")
        Path(args.md_out).write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(
        f"[FrontierRadar] avg_copy_score={avg_score}/100 | all_passed={all_passed} | "
        f"peers_reachable={reachable_cnt}/{len(peers)}"
    )
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
