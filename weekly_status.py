"""
weekly_status.py

Reads the parts tracker (EV_PE_Program_Tracker.xlsx) and writes the weekly
status note for the program review: what is late, what is blocking the next
build, how ready each unit is, and what we need to chase this week.

Run it from this folder:
    python weekly_status.py
    python weekly_status.py --as-of 2026-12-14
    python weekly_status.py --file some_other_copy.xlsx

The note is saved in reports/ as a markdown file, so it can be pasted into a
mail or a Teams/Slack message.
"""

import argparse
from datetime import date, datetime
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

TRACKER_FILE = "EV_PE_Program_Tracker.xlsx"
NEXT_BUILD = "Proto-2"

INPUT_COLUMNS = ["Part ID", "Unit", "Part", "Category", "Vendor", "Qty per unit", "Needed for Proto-2",
                 "Stage", "PO no.", "PO date", "Sample due", "Sample received", "Test status", "Owner", "Remarks"]

# same weights as the Lists sheet in the workbook
STAGE_WEIGHT = {
    "Design": 0.0,
    "Sample ordered": 0.2,
    "Sample received": 0.4,
    "In testing": 0.6,
    "Approved": 0.85,
    "Production ready": 1.0,
}


def read_as_of_date(path):
    # the status date sits in the yellow cell on the Dashboard sheet
    wb = load_workbook(path, data_only=True, read_only=True)
    value = wb["Dashboard"]["D4"].value
    wb.close()
    if isinstance(value, datetime):
        return value.date()
    return date.today()


def load_tables(path):
    # row 4 is the header row on these sheets (rows 1-3 are the title and notes)
    parts = pd.read_excel(path, sheet_name="Tracker", header=3)
    actions = pd.read_excel(path, sheet_name="Actions", header=3)
    milestones = pd.read_excel(path, sheet_name="Milestones", header=3)

    # only keep the columns people actually type in - the formula columns are
    # recalculated below so the note doesn't depend on Excel having saved them
    parts = parts[INPUT_COLUMNS]
    parts = parts.dropna(subset=["Part ID"])
    actions = actions.dropna(subset=["#"])
    milestones = milestones.dropna(subset=["Milestone"])

    for col in ["PO date", "Sample due", "Sample received"]:
        parts[col] = pd.to_datetime(parts[col]).dt.date
    for col in ["Raised on", "Due"]:
        actions[col] = pd.to_datetime(actions[col]).dt.date
    for col in ["Planned", "Forecast or actual"]:
        milestones[col] = pd.to_datetime(milestones[col]).dt.date
    return parts, actions, milestones


def is_blank(x):
    return x is None or pd.isna(x)


def add_status_columns(parts, as_of):
    # keeping these rules exactly the same as the sheet, otherwise the
    # numbers in the mail won't match the dashboard
    days_late, overdue_now, rag, blocking = [], [], [], []

    for _, row in parts.iterrows():
        due, got = row["Sample due"], row["Sample received"]
        not_received = is_blank(got) and not is_blank(due)

        if is_blank(due):
            late = 0
        elif not is_blank(got):
            late = max(0, (got - due).days)
        else:
            late = max(0, (as_of - due).days)
        days_late.append(late)
        overdue_now.append(late if not_received else 0)

        if row["Test status"] == "Failed":
            status = "Red"
        elif row["Needed for Proto-2"] == "Y" and row["Stage"] == "Design":
            status = "Red"  # needed for the build and we haven't even ordered it
        elif not_received and (as_of - due).days > 7:
            status = "Red"
        elif not_received and (due - as_of).days <= 7:
            status = "Amber"
        else:
            status = "Green"
        rag.append(status)

        blocks = row["Needed for Proto-2"] == "Y" and (is_blank(got) or row["Test status"] == "Failed")
        blocking.append(blocks)

    parts = parts.copy()
    parts["days_late"] = days_late
    parts["overdue_now"] = overdue_now
    parts["status"] = rag
    parts["blocks_build"] = blocking
    parts["readiness"] = parts["Stage"].map(STAGE_WEIGHT).fillna(0)
    return parts


def why_blocking(row):
    if row["Test status"] == "Failed":
        return "Failed test"
    if row["overdue_now"] > 0:
        return f"Sample {row['overdue_now']} days late"
    return f"Sample due {row['Sample due']:%d %b}"


def pct(x):
    return f"{round(x * 100)}%"


def build_note(parts, actions, milestones, as_of):
    lines = []
    build = milestones[milestones["Milestone"].str.startswith(NEXT_BUILD)]
    if len(build):
        b = build.iloc[0]
        slip = (b["Forecast or actual"] - b["Planned"]).days
        build_line = (f"{NEXT_BUILD}: planned {b['Planned']:%d %b %Y}, forecast "
                      f"{b['Forecast or actual']:%d %b %Y} ({slip} days late)" if slip > 0
                      else f"{NEXT_BUILD}: on plan for {b['Planned']:%d %b %Y}")
    else:
        build_line = f"{NEXT_BUILD}: no milestone found"

    total = len(parts)
    approved = parts["Stage"].isin(["Approved", "Production ready"]).sum()
    overdue = parts[parts["overdue_now"] > 0]
    blockers = parts[parts["blocks_build"]]
    red = (parts["status"] == "Red").sum()
    amber = (parts["status"] == "Amber").sum()

    acts = actions.copy()
    acts["days_over"] = [
        (as_of - d).days if (s == "Open" and not is_blank(d) and as_of > d) else 0
        for s, d in zip(acts["Status"], acts["Due"])
    ]
    late_actions = acts[acts["days_over"] > 0]

    lines.append("# Weekly status: PE-100 power electronics")
    lines.append("")
    lines.append(f"Status as of {as_of:%d %b %Y}. {build_line}.")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- {total} parts tracked; {approved} approved or production ready ({pct(approved / total)}), "
                 f"weighted readiness {pct(parts['readiness'].mean())}.")
    lines.append(f"- {len(overdue)} samples overdue across {overdue['Vendor'].nunique()} vendors; "
                 f"{len(blockers)} parts are blocking {NEXT_BUILD}.")
    lines.append(f"- {red} red and {amber} amber items.")
    lines.append(f"- {len(late_actions)} review action(s) overdue.")
    lines.append("")

    lines.append("## Readiness by unit")
    lines.append("")
    lines.append(f"| Unit | Parts | Approved | Readiness | Blocking {NEXT_BUILD} |")
    lines.append("| --- | --- | --- | --- | --- |")
    for unit, grp in parts.groupby("Unit", sort=False):
        ok = grp["Stage"].isin(["Approved", "Production ready"]).sum()
        lines.append(f"| {unit} | {len(grp)} | {ok} | {pct(grp['readiness'].mean())} | {int(grp['blocks_build'].sum())} |")
    lines.append("")

    lines.append(f"## Blocking {NEXT_BUILD}")
    lines.append("")
    if blockers.empty:
        lines.append("Nothing is blocking the build right now.")
    else:
        lines.append("| Part | Vendor | Why | Owner | Remarks |")
        lines.append("| --- | --- | --- | --- | --- |")
        for _, r in blockers.sort_values("overdue_now", ascending=False).iterrows():
            remark = "" if is_blank(r["Remarks"]) else r["Remarks"]
            lines.append(f"| {r['Part ID']} {r['Part']} | {r['Vendor']} | {why_blocking(r)} | {r['Owner']} | {remark} |")
    lines.append("")

    lines.append("## Late samples by vendor")
    lines.append("")
    if overdue.empty:
        lines.append("No samples are overdue.")
    else:
        lines.append("| Vendor | Samples overdue | Worst delay (days) | Parts |")
        lines.append("| --- | --- | --- | --- |")
        by_vendor = overdue.groupby("Vendor").agg(count=("Part ID", "count"), worst=("overdue_now", "max"),
                                                  ids=("Part ID", lambda s: ", ".join(s)))
        for vendor, v in by_vendor.sort_values(["worst", "count"], ascending=False).iterrows():
            lines.append(f"| {vendor} | {v['count']} | {v['worst']} | {v['ids']} |")
    lines.append("")

    failed = parts[parts["Test status"] == "Failed"]
    if not failed.empty:
        lines.append("## Failed tests")
        lines.append("")
        for _, r in failed.iterrows():
            note = "" if is_blank(r["Remarks"]) else f": {r['Remarks']}"
            lines.append(f"- {r['Part ID']} {r['Part']} ({r['Vendor']}){note}")
        lines.append("")

    lines.append("## Overdue actions")
    lines.append("")
    if late_actions.empty:
        lines.append("None.")
    for _, a in late_actions.iterrows():
        lines.append(f"- {a['#']}: {a['Action']} ({a['Owner']}, due {a['Due']:%d %b}, {a['days_over']} days overdue)")
    lines.append("")

    lines.append("## Milestones")
    lines.append("")
    lines.append("| Milestone | Planned | Forecast or actual | Slip (days) | Done |")
    lines.append("| --- | --- | --- | --- | --- |")
    for _, m in milestones.iterrows():
        slip = (m["Forecast or actual"] - m["Planned"]).days
        lines.append(f"| {m['Milestone']} | {m['Planned']:%d %b %Y} | {m['Forecast or actual']:%d %b %Y} | {slip} | {m['Done']} |")
    lines.append("")

    # the "asks" are the part people actually read, so keep them short
    lines.append("## Asks for this week")
    lines.append("")
    asks = []
    for _, r in failed.iterrows():
        asks.append(f"Get a fix plan and a new sample date for {r['Part ID']} {r['Part']} from {r['Vendor']}.")
    for _, r in overdue.sort_values("overdue_now", ascending=False).iterrows():
        if r["status"] == "Red":
            asks.append(f"Escalate {r['Part ID']} {r['Part']} with {r['Vendor']} ({r['overdue_now']} days late).")
    soon = blockers[(blockers["overdue_now"] == 0) & (blockers["Test status"] != "Failed")]
    for _, r in soon.iterrows():
        asks.append(f"Confirm {r['Vendor']} ships {r['Part ID']} {r['Part']} by {r['Sample due']:%d %b}.")
    for _, a in late_actions.iterrows():
        asks.append(f"Close {a['#']} ({a['Owner']}).")
    if not asks:
        asks.append("Nothing urgent this week.")
    for i, ask in enumerate(asks, start=1):
        lines.append(f"{i}. {ask}")
    lines.append("")
    lines.append("_Generated from the tracker by weekly_status.py. Sample data._")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Write the weekly status note from the parts tracker.")
    ap.add_argument("--file", default=TRACKER_FILE, help="path to the tracker workbook")
    ap.add_argument("--as-of", help="status date as YYYY-MM-DD (default: the date on the Dashboard sheet)")
    ap.add_argument("--out", default="reports", help="folder for the note")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.exists():
        raise SystemExit(f"Can't find {path}. Run this from the project folder or pass --file.")

    as_of = date.fromisoformat(args.as_of) if args.as_of else read_as_of_date(path)
    parts, actions, milestones = load_tables(path)
    parts = add_status_columns(parts, as_of)

    note = build_note(parts, actions, milestones, as_of)
    out_dir = Path(args.out)
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / f"weekly_status_{as_of.isoformat()}.md"
    out_file.write_text(note, encoding="utf-8")

    blockers = int(parts["blocks_build"].sum())
    overdue = int((parts["overdue_now"] > 0).sum())
    print(f"As of {as_of}: {overdue} samples overdue, {blockers} parts blocking {NEXT_BUILD}.")
    print(f"Saved {out_file}")


if __name__ == "__main__":
    main()
