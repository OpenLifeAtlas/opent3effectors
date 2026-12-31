# Phase 6 — Automated Living-Evidence Refresh Setup (Inactive Blueprint)

Nothing is scheduled or running in the background yet. Use any of the three options below whenever you decide to turn on recurring refreshes for **OpenT3Effectors**.

## What `automation/refresh_living_evidence.py` Does
1. Re-runs `t3epreprints/scripts/discover_preprints.py` (Europe PMC `SRC:PPR`, CrossRef `posted-content`, OpenAlex `preprint`, bioRxiv/medRxiv official APIs across all subject tails, and arXiv Atom).
2. Optionally retries up to `--max-e7` remaining `E7_UNAVAILABLE_FULLTEXT` preprints with polite `--e7-delay` spacing and immediate stop-on-403/429/503 (zero anti-bot bypass).
3. Re-runs `t3epreprints/scripts/build_t3epreprints.py` (multi-API peer-reviewed graduation check, Active vs. Archive split, deterministic `R1`–`R7` ranking, and all non-punitive/provenance/overlap linters).
4. Re-runs `reft3effectors/scripts/build_reft3effectors.py` (refreshes UniProtKB Swiss-Prot + `T3Epedia` + `T3Epreprints` + `AllT3Effectors` cross-links).
5. Re-runs `portal/scripts/build_portal_data.py` to regenerate the static web bundle (`portal/data/ot3e_bundle.js`).
6. Writes a timestamped JSON report to `automation/logs/refresh_<timestamp>.json` and exits nonzero on any error or linter regression.

*Note:* New preprints discovered by step 1 or PDFs rescued by step 2 still need full-text claim extraction + `verify_provenance.py` + non-punitive review JSONs (manual or agent-assisted via `/dataset-curator` + `/swarm`) before they appear in `t3epreprints_active.json`.

## Manual Smoke Tests
```bash
# Dry run (zero network calls, zero file changes)
python3 automation/refresh_living_evidence.py --dry-run

# Local rebuild + linter verification (uses cached graduation_check.json)
python3 automation/refresh_living_evidence.py --skip-discovery --skip-e7-retry --skip-network-graduation --skip-reft3

# Full live monthly refresh
python3 automation/refresh_living_evidence.py --max-e7 15 --e7-delay 2.5
```

## Option 1 — Antigravity `/schedule` (Recommended)
Run `/schedule` in chat with a prompt such as:
> Every Monday at 09:00, run `python3 automation/refresh_living_evidence.py --max-e7 10 --e7-delay 3.0` inside `OpenT3Effectors/`, summarize newly discovered preprints, newly rescued E7 PDFs, newly graduated Active→Archive VoRs, and confirm zero linter regressions.

## Option 2 — GitHub Actions Cron (Template Included)
Copy `automation/github_actions_refresh.yml.template` to `.github/workflows/refresh_living_evidence.yml` after pushing this folder to a GitHub repository. Add optional repository secrets `OPENALEX_API_KEY` and `USER_EMAIL` if desired.

## Option 3 — macOS `launchd` (Local Weekly Job)
Create `~/Library/LaunchAgents/org.openlifeatlas.opent3effectors.refresh.plist` pointing `ProgramArguments` to `/usr/bin/python3`, `automation/refresh_living_evidence.py`, and `--max-e7`, `10`, with `WorkingDirectory` set to your local `OpenT3Effectors/` path and `StartCalendarInterval` set to Monday 09:00. Load later with `launchctl load`.
