# EV Power Electronics Program Tracker

A program tracker and a weekly status script for a sample power electronics program on a small electric cargo vehicle. The program covers three units: the motor controller, the DC-DC converter and the on-board charger.

I made this to understand how a program team keeps a hardware build on schedule. The questions it answers are the ones that come up in every weekly review: which parts are where, which vendor is late, what is blocking the next prototype build, and how all of that turns into a short status update for the team.

**All parts, vendors, dates and names in this repo are made up for practice.**

![Dashboard](screenshots/dashboard.png)

## What's in here

| File | What it is |
| --- | --- |
| `EV_PE_Program_Tracker.xlsx` | The tracker. Opens in Excel, ONLYOFFICE or LibreOffice. |
| `EV_PE_Program_Dashboard.pbix` | The same weekly status as a one-page Power BI report. |
| `weekly_status.py` | Reads the tracker and writes the weekly status note. |
| `reports/weekly_status_2026-12-14.md` | An example note for the 14 Dec 2026 review. |
| `screenshots/` | The spreadsheet dashboard, the tracker and the Power BI page. |

The workbook has these sheets:

- **Dashboard**: eight headline numbers and three charts. Change the yellow "Status as of" date before each review and everything updates.
- **Tracker**: one row per part (40 parts). Unit, vendor, quantity, whether it is needed for the next build, stage, PO number and date, sample due and received dates, test status, owner and remarks.
- **Vendors**: overdue samples, worst current delay, red items and on-time receipts for each vendor.
- **Readiness**: readiness for each unit, how many parts are blocking the next build, and the stage mix behind the stacked chart.
- **Milestones**: planned vs forecast dates from design freeze to start of production, with the slip in days.
- **Actions**: action items from the weekly review minutes, with owner, due date and days overdue.
- **ReadMe**: how to use the file.

The white columns are the ones you type in. The columns with dark headers on the right are formulas, so nothing has to be counted by hand.

![Tracker](screenshots/tracker.png)

## How the status works

Each part moves through six stages: Design, Sample ordered, Sample received, In testing, Approved, Production ready.

**Red / Amber / Green**

- **Red**: the part failed its test, its sample is more than 7 days late, or it is needed for the next build and is still in design (no PO raised).
- **Amber**: the sample is late by 1 to 7 days, or it is due in the next 7 days and hasn't arrived.
- **Green**: everything else.

**Blocking the next build**

A part blocks Proto-2 if it is needed for that build and its sample has not arrived yet or has failed its test.

**Readiness**

Each stage has a weight: Design 0%, Sample ordered 20%, Sample received 40%, In testing 60%, Approved 85%, Production ready 100%. A unit's readiness is the average weight of its parts. These weights are my own scale, not a standard.

## Power BI version

`EV_PE_Program_Dashboard.pbix` shows the same review on one page:

- six cards: parts tracked, approved share, weighted readiness, samples overdue, parts blocking Proto-2 and the Proto-2 slip
- overdue samples by vendor
- weighted readiness by unit
- parts by unit and stage
- the parts blocking Proto-2, sorted by how late they are
- the milestone plan with planned and forecast dates

![Power BI dashboard](screenshots/powerbi_dashboard.png)

It has two tables, `Parts` and `Milestones`, loaded from the tracker as it stood on the 14 Dec 2026 status date. These are the DAX measures in the model:

```
Parts tracked       = COUNTROWS ( Parts )
Approved or ready   = CALCULATE ( COUNTROWS ( Parts ), Parts[Stage] IN { "Approved", "Production ready" } ) + 0
Approved share      = DIVIDE ( [Approved or ready], [Parts tracked] )
Weighted readiness  = DIVIDE ( AVERAGE ( Parts[Readiness %] ), 100 )
Samples overdue     = CALCULATE ( COUNTROWS ( Parts ), Parts[Overdue days] > 0 ) + 0
Blocking Proto-2    = CALCULATE ( COUNTROWS ( Parts ), Parts[Blocks Proto-2] = "Yes" ) + 0
Red items           = CALCULATE ( COUNTROWS ( Parts ), Parts[Status] = "Red" ) + 0
Worst delay (days)  = MAX ( Parts[Overdue days] ) + 0
Proto-2 slip (days) = CALCULATE ( MAX ( Milestones[Slip days] ), Milestones[Milestone] = "Proto-2 build" )
```

The `+ 0` keeps a card at 0 instead of blank when a filter leaves nothing to count. Clicking a bar, a vendor for example, filters the cards and tables to that vendor and highlights it in the other charts.

## Weekly status script

```
pip install -r requirements.txt
python weekly_status.py
```

By default it uses the date in the Dashboard's yellow cell. You can also pass a date or point it at another copy of the file:

```
python weekly_status.py --as-of 2026-12-21
python weekly_status.py --file path/to/EV_PE_Program_Tracker.xlsx
```

It writes `reports/weekly_status_<date>.md` with:

- a summary (parts tracked, approved, readiness, overdue samples, blockers)
- readiness by unit
- the parts blocking the next build and why
- late samples grouped by vendor
- failed tests and overdue actions
- the milestone table
- a numbered list of "asks for this week": who to chase and what to escalate

The script applies the same rules as the spreadsheet, so the numbers in the note match the dashboard.

## What I'd add next

- Connect the Power BI file straight to the workbook so it refreshes with the tracker (right now it holds the 14 Dec data)
- Reading PO and delivery data straight from an ERP export instead of typing it in
- Sending the weekly note by email automatically
