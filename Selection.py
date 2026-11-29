"""Select the reviewed healthcare ransomware cases and create an audit log."""

import csv
import hashlib
import json
import zipfile
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
YEARS = (2020, 2021, 2022, 2023)


def load_csv(filename):
    with (FOLDER / filename).open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def save_csv(filename, rows):
    with (FOLDER / filename).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def uuid_hash(incident):
    return hashlib.sha256(incident["uuid"].encode("utf-8")).hexdigest()


def main():
    incidents = load_csv("incidents.csv")
    with (FOLDER / "decision.json").open("r", encoding="utf-8") as file:
        decisions = json.load(file)

    selected = []
    excluded = []
    audit = []
    used_decisions = set()
    selected_ids = set()

    # The archive contains the original incident records and source details.
    with zipfile.ZipFile(FOLDER / "incidents.zip") as archive:
        for year in YEARS:
            candidates = []
            for incident in incidents:
                if incident["sector"] == "Healthcare":
                    if incident["incident-date"].startswith(str(year)):
                        candidates.append(incident)

            candidates.sort(key=uuid_hash)
            count = 0

            for rank, incident in enumerate(candidates, start=1):
                if count == 6:
                    break

                key = str(year) + ":" + str(rank)
                if key not in decisions:
                    raise ValueError("Missing decision for " + key)

                review = decisions[key]
                used_decisions.add(key)

                if review["victim"] != incident["victim"]:
                    raise ValueError("Victim does not match dataset at " + key)

                decision = review["decision"]
                if decision not in ("Include", "Exclude"):
                    raise ValueError("Invalid decision at " + key)

                if not review.get("reason") or not review.get("url"):
                    raise ValueError("Missing reason or source URL at " + key)

                # Confirm the incident UUID is present in the original archive.
                path = "incidents/" + incident["uuid"] + ".json"
                original = json.loads(archive.read(path))
                source_urls = [s.get("url", "") for s in original.get("sources", [])]
                dataset_url = review.get("dataset_source_url", "")
                if dataset_url and dataset_url not in source_urls:
                    raise ValueError("Source does not match archive at " + key)

                row = {
                    "year": year,
                    "rank": rank,
                    "victim": incident["victim"],
                    "incident_date": incident["incident-date"],
                    "uuid": incident["uuid"],
                    "sha256_uuid": uuid_hash(incident),
                    "decision": decision,
                    "reason": review["reason"],
                    "source_url": review["url"],
                    "dataset_source_url": dataset_url,
                    "evidence_excerpt": review.get("evidence", ""),
                    "verification_note": review.get("verification_note", ""),
                }
                audit.append(row)

                if decision == "Include":
                    if incident["uuid"] in selected_ids:
                        raise ValueError("Duplicate UUID: " + incident["uuid"])
                    selected_ids.add(incident["uuid"])
                    selected.append(row)
                    count += 1
                else:
                    excluded.append(row)

            if count != 6:
                raise ValueError("Expected 6 selected cases in " + str(year))

    if len(selected) != 24:
        raise ValueError("Expected 24 selected cases")
    if used_decisions != set(decisions):
        raise ValueError("Unused or unexpected decisions in decision.json")

    save_csv("final_24.csv", selected)
    save_csv("exclusion_log.csv", excluded)
    save_csv("selection_audit.csv", audit)

    print("Selected:", len(selected))
    print("Excluded:", len(excluded))
    print("Audit records:", len(audit))
    print("All selection checks passed.")


if __name__ == "__main__":
    main()
