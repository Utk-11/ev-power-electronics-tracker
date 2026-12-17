# Weekly status: PE-100 power electronics

Status as of 14 Dec 2026. Proto-2: planned 11 Jan 2027, forecast 18 Jan 2027 (7 days late).

## Summary

- 40 parts tracked; 16 approved or production ready (40%), weighted readiness 53%.
- 7 samples overdue across 5 vendors; 7 parts are blocking Proto-2.
- 5 red and 5 amber items.
- 1 review action(s) overdue.

## Readiness by unit

| Unit | Parts | Approved | Readiness | Blocking Proto-2 |
| --- | --- | --- | --- | --- |
| Motor controller | 15 | 7 | 63% | 4 |
| DC-DC converter | 12 | 7 | 65% | 3 |
| On-board charger | 13 | 2 | 30% | 0 |

## Blocking Proto-2

| Part | Vendor | Why | Owner | Remarks |
| --- | --- | --- | --- | --- |
| DC-01 Planar transformer | Kaveri Magnetics | Sample 14 days late | RS | Core material shortage at vendor |
| MC-03 Current sensor, Hall effect | Narmada Sensors | Sample 10 days late | RS | Dispatch slipped; new date not confirmed |
| DC-02 Output inductor | Kaveri Magnetics | Sample 6 days late | RS | Same core shortage as DC-01 |
| MC-12 Copper busbar set | Ganga Connectors | Sample 4 days late | NJ | Waiting on plating at vendor |
| MC-01 Power MOSFET module, 100 V | Northstar Semicon | Failed test | AK | Failed thermal cycling at 85 °C; revised samples promised |
| MC-06 Power PCB, 4 oz copper | Sutlej PCB Works | Sample due 18 Dec | PM | Rev B layout; due this week |
| DC-10 Housing | Yamuna Castings | Sample due 21 Dec | NJ |  |

## Late samples by vendor

| Vendor | Samples overdue | Worst delay (days) | Parts |
| --- | --- | --- | --- |
| Kaveri Magnetics | 2 | 14 | DC-01, DC-02 |
| Aravali Thermal | 1 | 11 | OBC-11 |
| Narmada Sensors | 2 | 10 | MC-03, OBC-13 |
| Indus Passives | 1 | 5 | OBC-05 |
| Ganga Connectors | 1 | 4 | MC-12 |

## Failed tests

- MC-01 Power MOSFET module, 100 V (Northstar Semicon): Failed thermal cycling at 85 °C; revised samples promised

## Overdue actions

- A-02: Confirm a new dispatch date for the current sensors with Narmada (RS, due 10 Dec, 4 days overdue)

## Milestones

| Milestone | Planned | Forecast or actual | Slip (days) | Done |
| --- | --- | --- | --- | --- |
| Design freeze | 15 Oct 2026 | 15 Oct 2026 | 0 | Y |
| Proto-1 build | 16 Nov 2026 | 18 Nov 2026 | 2 | Y |
| Proto-2 build | 11 Jan 2027 | 18 Jan 2027 | 7 | N |
| Design validation tests complete | 22 Feb 2027 | 01 Mar 2027 | 7 | N |
| Production validation and PPAP | 29 Mar 2027 | 05 Apr 2027 | 7 | N |
| Start of production (SOP) | 03 May 2027 | 03 May 2027 | 0 | N |

## Asks for this week

1. Get a fix plan and a new sample date for MC-01 Power MOSFET module, 100 V from Northstar Semicon.
2. Escalate DC-01 Planar transformer with Kaveri Magnetics (14 days late).
3. Escalate OBC-11 Heatsink with fan with Aravali Thermal (11 days late).
4. Escalate MC-03 Current sensor, Hall effect with Narmada Sensors (10 days late).
5. Escalate OBC-13 Current sensor with Narmada Sensors (10 days late).
6. Confirm Sutlej PCB Works ships MC-06 Power PCB, 4 oz copper by 18 Dec.
7. Confirm Yamuna Castings ships DC-10 Housing by 21 Dec.
8. Close A-02 (RS).

_Generated from the tracker by weekly_status.py. Sample data._
