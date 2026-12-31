#!/usr/bin/env python3
"""Automated living-evidence refresh pipeline for OpenT3Effectors (Phase 6).

NOT activated on a schedule yet — run manually or hook up to /schedule,
launchd, or GitHub Actions using the templates in `automation/`.

Steps executed (all relative to OpenT3Effectors/):
  1. Re-run `t3epreprints/scripts/discover_preprints.py` (incl. medRxiv subject tails
     and all 5 scholarly APIs; optional --skip-biorxiv-scan for fast checks).
  2. Optional gentle retry of remaining `E7_UNAVAILABLE_FULLTEXT` preprints
     (instant stop on HTTP 403/429/503; zero anti-bot bypass).
  3. Re-run `t3epreprints/scripts/build_t3epreprints.py` (multi-API graduation check,
     Active vs. Archive split, deterministic R1-R7 ranking, full linters).
  4. Re-run `reft3effectors/scripts/build_reft3effectors.py` (refresh cross-links
     across T3Epedia, T3Epreprints, and AllT3Effectors; optional --skip-reft3).
  5. Re-run `portal/scripts/build_portal_data.py` to regenerate the static portal bundle.
  6. Write a timestamped JSON report to `automation/logs/refresh_<timestamp>.json`
     and exit nonzero if any automated linter reports a regression.

Python 3 standard library only. Zero hardcoded absolute user paths.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

WORKSPACE_ROOT = pathlib.Path(__file__).resolve().parents[1]
LOGS_DIR = WORKSPACE_ROOT / "automation" / "logs"
SSL_CTX = ssl.create_default_context()


def run_step(label: str, cmd: list[str], dry_run: bool) -> dict[str, Any]:
    t0 = time.time()
    if dry_run:
        return {"step": label, "command": cmd, "status": "dry_run", "returncode": 0, "duration_s": 0.0}
    proc = subprocess.run(cmd, cwd=str(WORKSPACE_ROOT), capture_output=True, text=True)
    dt_s = round(time.time() - t0, 2)
    return {
        "step": label,
        "command": cmd,
        "status": "ok" if proc.returncode == 0 else "error",
        "returncode": proc.returncode,
        "duration_s": dt_s,
        "stdout_tail": proc.stdout.strip().splitlines()[-12:],
        "stderr_tail": proc.stderr.strip().splitlines()[-8:],
    }


def retry_e7_gentle(max_items: int, delay_s: float, dry_run: bool) -> dict[str, Any]:
    """Polite legal OA retry of E7_UNAVAILABLE_FULLTEXT preprints (stops on 403/429/503)."""
    sel_path = WORKSPACE_ROOT / "t3epreprints" / "data" / "selected_preprints.json"
    dl_dir = WORKSPACE_ROOT / "t3epreprints" / "downloads"
    if not sel_path.is_file():
        return {"step": "e7_retry", "status": "skipped_no_selected_file", "rescued": 0}
    if dry_run:
        return {"step": "e7_retry", "status": "dry_run", "rescued": 0, "max_items": max_items}

    selected = json.loads(sel_path.read_text(encoding="utf-8"))
    pending = []
    for r in selected:
        dname = re.sub(r"[^a-zA-Z0-9._-]+", "_", r.get("doi") or "")
        pdir = dl_dir / dname
        has_pdf = pdir.is_dir() and any(f.read_bytes()[:5] == b"%PDF-" for f in pdir.glob("*.pdf"))
        if not has_pdf and r.get("pdf_url"):
            pending.append((r, dname))

    rescued: list[str] = []
    blocked_hosts: set[str] = set()
    ua = "OpenT3Effectors-Refresh/1.0"
    for r, dname in pending[:max_items]:
        url = str(r.get("pdf_url") or "")
        host = urllib.parse.urlparse(url).netloc
        if not host or host in blocked_hosts:
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/pdf"})
            with urllib.request.urlopen(req, timeout=20, context=SSL_CTX) as resp:
                data = resp.read()
                if resp.status == 200 and data[:5] == b"%PDF-" and len(data) > 5000:
                    out = dl_dir / dname
                    out.mkdir(parents=True, exist_ok=True)
                    (out / "main.pdf").write_bytes(data)
                    (out / "logs.json").write_text(json.dumps([{
                        "doi": r["doi"],
                        "dirname": dname,
                        "found": {"fulltext_pdf": {"source": url, "license": "preprint_open_access", "filenames": ["main.pdf"]}},
                        "logs": [f"HTTP 200 scheduled E7 retry ({len(data)} bytes)"],
                    }], indent=2) + "\n", encoding="utf-8")
                    rescued.append(r["preprint_id"])
            time.sleep(delay_s)
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 503):
                blocked_hosts.add(host)
        except Exception:
            pass

    return {
        "step": "e7_retry",
        "status": "ok",
        "checked": min(len(pending), max_items),
        "remaining_e7_before": len(pending),
        "rescued_count": len(rescued),
        "rescued_ids": rescued,
        "blocked_hosts": sorted(blocked_hosts),
    }


def check_linters() -> list[str]:
    issues: list[str] = []
    audit_path = WORKSPACE_ROOT / "t3epreprints" / "data" / "t3epreprints_audit.json"
    if audit_path.is_file():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        pg = audit.get("provenance_gate") or {}
        if pg.get("rejected_records", 0) != 0:
            issues.append(f"t3epreprints rejected_records={pg.get('rejected_records')}")
        if pg.get("ungrounded_field_counts"):
            issues.append(f"t3epreprints ungrounded_fields={len(pg['ungrounded_field_counts'])}")
        if pg.get("missing_box_fields", 0) != 0:
            issues.append(f"t3epreprints missing_box_fields={pg.get('missing_box_fields')}")
        ln = audit.get("linters") or {}
        for k in (
            "punitive_hit_count",
            "prestige_hit_count",
            "numeric_score_key_hit_count",
            "p5_token_leaks",
            "legacy_framework_leaks",
            "hardcoded_users_path_leaks_t3epreprints",
            "hardcoded_users_path_leaks_t3epedia",
            "hardcoded_users_path_leaks_scripts",
            "e1_overlap_count",
            "active_archive_overlap_count",
        ):
            if ln.get(k, 0) != 0:
                issues.append(f"linter {k}={ln.get(k)}")
    t3e_audit_path = WORKSPACE_ROOT / "t3epedia" / "data" / "t3epedia_audit.json"
    if t3e_audit_path.is_file():
        t3a = json.loads(t3e_audit_path.read_text(encoding="utf-8"))
        if t3a.get("temporal_continuity", {}).get("empty_years"):
            issues.append(f"t3epedia empty_years={t3a['temporal_continuity']['empty_years']}")
    return issues


def main() -> None:
    parser = argparse.ArgumentParser(description="OpenT3Effectors living-evidence refresh orchestrator (Phase 6).")
    parser.add_argument("--dry-run", action="store_true", help="Print planned steps without making network calls or edits.")
    parser.add_argument("--skip-discovery", action="store_true", help="Skip multi-API preprint discovery.")
    parser.add_argument("--skip-e7-retry", action="store_true", help="Skip gentle E7 PDF retry.")
    parser.add_argument("--skip-network-graduation", action="store_true", help="Reuse cached graduation_check.json.")
    parser.add_argument("--skip-reft3", action="store_true", help="Skip live UniProtKB RefT3Effectors rebuild.")
    parser.add_argument("--max-e7", type=int, default=15, help="Max E7 preprints to retry per run (default: 15).")
    parser.add_argument("--e7-delay", type=float, default=2.5, help="Polite delay between E7 requests in seconds.")
    args = parser.parse_args()

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    py = sys.executable

    steps: list[dict[str, Any]] = []
    if not args.skip_discovery:
        steps.append(run_step("discover_preprints", [py, "t3epreprints/scripts/discover_preprints.py"], args.dry_run))
    if not args.skip_e7_retry:
        steps.append(retry_e7_gentle(args.max_e7, args.e7_delay, args.dry_run))

    build_cmd = [py, "t3epreprints/scripts/build_t3epreprints.py"]
    if args.skip_network_graduation:
        build_cmd.append("--skip-network-graduation")
    steps.append(run_step("build_t3epreprints", build_cmd, args.dry_run))

    if not args.skip_reft3:
        steps.append(run_step("build_reft3effectors", [py, "reft3effectors/scripts/build_reft3effectors.py"], args.dry_run))

    steps.append(run_step("build_portal_data", [py, "portal/scripts/build_portal_data.py"], args.dry_run))

    linter_issues = [] if args.dry_run else check_linters()
    step_errors = [s["step"] for s in steps if s.get("status") == "error"]

    report = {
        "timestamp_utc": ts,
        "dry_run": args.dry_run,
        "steps": steps,
        "step_errors": step_errors,
        "linter_issues": linter_issues,
        "overall_status": "dry_run" if args.dry_run else ("ok" if not step_errors and not linter_issues else "needs_attention"),
    }
    log_path = LOGS_DIR / f"refresh_{ts}.json"
    log_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print(f"Refresh report saved: automation/logs/{log_path.name}")
    print(f"Status: {report['overall_status']} | step_errors={step_errors} | linter_issues={linter_issues}")
    if step_errors or linter_issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
