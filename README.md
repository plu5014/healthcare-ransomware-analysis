# Healthcare Ransomware Disruption and Recovery Analysis. — reviewed handoff

This folder contains a reproducible selection of 24 healthcare ransomware-related incidents from Ransomware Decade v1.0.0 for 2020–2023.

## Files

- `Selection.py` — runs the selection using the recorded decisions.
- `decision.json` — inclusion/exclusion decisions, reasons, evidence links, and evidence-quality notes.
- `incidents.csv`, `incidents.zip`, `schema.json` — original dataset files.
- `24list.xlsx` — `Final 24` and `Exclusions` worksheets, updated to match the script output.

## Run

With Python 3.9+ installed, keep these files together and run:

```bash
python Selection.py
```

The script creates `final_24.csv`, `exclusion_log.csv`, and `selection_audit.csv`. No additional Python packages are needed.

## Selection rules

Filter to Healthcare, incident dates 2020–2023, rank by SHA-256 of UUID separately within each year, and select six eligible care-delivery incidents per year. Exclusions and replacements are recorded in `decision.json`.

## Analysis and report files
- Final Analysis Report (...) files – the group's final workbook, one file per tab: coding guide, all 24 coded incidents with sources, double coding, comparison and agreed decisions, service analysis, workaround & recovery analysis, reporting gaps
- ACM_Report.pdf – final project report
