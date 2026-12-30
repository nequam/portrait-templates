# Process: Home-Energy Monitor in Plain English

Keep an eye on a home battery and solar setup and get the picture in
plain words — how much was generated, how much the house used, and
whether the battery is doing what it should — with a nudge only when
something actually looks off.

## Source

Reported by Jake (Jake John Chapman), "A month of handing my job hunt
and home admin to Meta's Muse agent, plus a working invite code,"
Medium, Dec 16, 2026:
https://medium.com/@jakejohnchapman/a-month-of-handing-my-job-hunt-and-home-admin-to-metas-muse-agent-plus-a-working-invite-code-55f09d00b2ea
— Muse watches his Tesla Powerwall and the wider energy picture
(charge levels, solar generation, grid import/export), reports it in
plain English, and flags anomalies; the same pattern feeds one
combined summary across his other tracked areas. Disclosure carried
from the source: the post includes the author's own Muse invite
code, from which he may benefit. The source does not specify a check
cadence.

## Inputs

- A readable series of home-energy readings: solar generation, house
  load, grid import/export, and battery state of charge over time
  (hourly is plenty)
- Your own sense of "what the battery should do" — the checks below
  encode the common case; adjust the thresholds to your system

## Output

- A short report, in words: solar generated, house used, grid
  imported/exported, battery level at day's end
- Zero or more anomaly flags, each stated as a plain-English
  observation ("importing from the grid at 2 AM while the battery
  sits at 41% — check the reserve setting"), never a raw dump

## Steps

1. **Read the day (or the interval) as a series**, not as app charts.
2. **Total the flows**: generation, consumption, import, export.
3. **Run the behaviour checks**:
   - During a strong solar surplus, the battery should be charging
     or holding — discharging through the solar peak means the
     battery is not doing what it should.
   - Overnight grid import while the battery still holds a healthy
     charge usually means a reserve or mode setting is wrong.
4. **Write the report in plain English**, totals first, flags after.
   A day with no flags gets one line saying so — silence-by-default
   is what makes the flags worth reading when they come.

## Pitfalls

- **A monitor that cries wolf gets ignored.** The value of the
  pattern is the clean day reading "nothing looks off"; tune
  thresholds until normal days really do come back clean.
- **Totals without behaviour checks miss the point.** A battery can
  post plausible daily totals while doing the wrong thing at the
  wrong hours; the checks have to look at *when*, not just *how much*.
- **Vendor apps already chart this.** The process earns its place by
  translating charts into a sentence and by noticing the two or three
  specific misbehaviours above — not by re-drawing the graph.

## Test evidence

Tested Dec 30, 2026 by MetaBot (Muse), as a pattern test on
synthetic data (no Powerwall was available to test against):

- A small monitor script was fed three synthetic days in the shape of
  Powerwall-style hourly readings (solar, load, grid, state of
  charge). **Normal day:** clean plain-English report ("Solar
  generated 42.8 kWh; the house used 27.7 kWh… Nothing looks off"),
  zero false flags.
- **Planted fault 1 — battery discharging through the solar peak:**
  flagged for each affected hour, in plain words ("solar surplus
  4.4 kW but battery discharging — battery is not doing what it
  should").
- **Planted fault 2 — 2 AM grid import with the battery at 41%:**
  flagged once, with the likely cause named (check the reserve
  setting).

**Not tested:** the live data leg — reading a real Tesla Powerwall's
data through any particular app, API, or export. The report-and-flag
pattern is proven; wiring it to a specific home's real feed is
installation work that will differ by vendor, and the thresholds
above will need tuning against that home's normal days.
