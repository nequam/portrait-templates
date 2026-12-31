# The Ongoing News Watch

> **Status: ongoing work in development.** This process is live and being tested against real stories (see Test evidence). Expect revisions as more use cases are added — other story types, other modules, longer runs. The core has survived one full month of daily use; the module set is expected to grow.

Follow one developing news story over days or months without the story dissolving into a pile of contradictory clippings. The watch separates *established* from *reported*, keeps the story's several dimensions in separate ledgers, scores its own predictions, and knows when to stop.

## Inputs and outputs

**Inputs:** a story worth following for weeks; one best-available deep-research document to serve as the baseline (or the willingness to build one — see step 1); a scheduled check (daily by default); a state file.

**Outputs:** a short periodic report (only material developments, each sourced); a state file carrying the baseline errata and the active ledgers; and, when the stop condition is met, a final report written from the state file alone.

## The core (every watch)

### 1. An authoritative baseline with a hard cutoff — and an errata list
Take the single best deep-research document available and declare it authoritative **as of a stated date and time**. Everything in it is "established" and is never re-reported as news. Anything learned later that contradicts it is reported explicitly as *an update to the baseline, with the new source named*. If no suitable document exists, build the baseline from the best primary reporting available and say so in it.

The baseline is **versioned, not venerated**: it carries a running errata list, and corrections to the baseline are reported with the same prominence as developments in the story. (In the first test, the baseline document misdated a public official's first statement by a day and repeated an early wrong age for an accused; both errors would have been repeated for months without the errata mechanism.) "Authoritative" means "the floor we argue from," never "infallible."

### 2. A state file, not a memory
One file carries the watch forward: last run date, items already reported, consecutive quiet-day count, next known milestones, baseline errata, and each active module's ledger. Each run reads the state file first and updates it last. The file is the watch; the chat is only its delivery channel.

### 3. Source discipline
- Prefer primary and original reporting: court records, official transcripts, named outlets doing their own reporting.
- **Syndication counts as one source.** Ten copies of the same article are one source, however many sites carry them.
- Attribute claims to their actual origin: a medical claim is "per the complaint, citing a treating doctor," not "doctors say."
- Allegations are labeled allegations, at every repetition, forever.
- When a hostile summary of an official statement circulates, fetch the statement's full text before repeating the summary. (In the first test, a mayor's press conference was widely framed as saying the opposite of what the official transcript shows.)
- **Absence is a finding, reported as such.** "No outlet has reported X" is weaker than "X did not happen," and the report must say which one it means.

### 4. Predictions, written down and scored
If the user (or the assistant) has a theory of how coverage will behave — e.g., "routine defense filings will be framed as outrage" — write it into the watch instructions with the dates on which it will be scored, and grade it in the open when the milestone arrives: borne out, partly borne out, or not borne out, with headlines as evidence.

A prediction can corrupt the watch that carries it — the watcher starts hunting for confirming coverage. Guard: the prediction names, in advance, what evidence would count *against* it, and quiet or contrary coverage in the window is reported with the same diligence as confirming coverage.

### 5. Amendments are instructions, not edits to history
When the scope changes mid-run (a module is added, the stop rule is suspended, a prediction is recorded), append the change to the task instructions as a dated amendment. The original instructions stay intact. Months later, the amendment trail *is* the record of what the watch was asked to do and when.

### 6. A stop condition, and protection against quiet
Define "the story has died" in advance: e.g., three consecutive checks with no substantive development **and** no milestone pending within seven days triggers a final report and ends the watch. Allow the user to suspend the stop condition through a known future milestone — stories go quiet before hearings, and a watch that dies in the lull misses the event it existed for. After a suspension expires, the original condition revives automatically; suspensions do not stack silently.

## The modules (choose at setup; add by amendment)

A watch is the core plus whichever modules the story actually has. Most stories need one or two; a story that seems to need all of them should be examined for whether it is really several stories.

- **Proceedings** (court cases, inquiries, regulatory actions): track each person's or party's matter *separately* — charges as filed vs. charges at arrest vs. charges that will actually proceed are three different facts. Record procedural posture and next date per party. Never merge two similarly named bills, cases, or people; near-duplicates are the most common corruption in a long watch.
- **Money** (fundraisers, settlements, public funds): track governance separately from totals — who controls the money, whether there is an independent trustee, any proposal to convert or reallocate the balance, demands for an accounting, and what has actually been paid out. Totals are easy to find; payouts often are not reported at all, and that absence is itself a finding.
- **Piggyback** (stories actors attach themselves to): record every actor who gains something from the story — legislation, funding, votes, positioning, assets under management. Per entry: actor, date, the act, its stated purpose, what the actor gains, and the **relabel test** — was this already happening, already funded, or already committed before the story gave it a name? Apply the test to all sides, including sympathetic ones; a fund announced by an organization the user supports gets the same entry format as one they oppose.
- **Claims** (science, health, disaster, conflict stories): a two-column ledger — claim as amplified vs. what the underlying source (paper, agency, dataset) actually supports — with the denominator wherever a rate or risk is quoted. Most distortion in these stories is denominator removal.
- **Implementation** (policy announcements): announced vs. funded vs. staffed vs. operating, as four separate states, revisited on a schedule. Announcements are not events.

## Cadence
Daily is a default, not a virtue. Match cadence to the story's clock: daily while events move, weekly once the story runs on court dates, and event-triggered (milestone ± 1 day) in the long tail. A watch that reports "no developments" thirty days running is spending the user's attention, not the story's.

## What this process is not
- **Not a dossier on private individuals.** People who become newsworthy involuntarily — victims' families, juvenile defendants, bystanders — are tracked only as the public record touches the story. If a court or a credible norm protects a name (juveniles above all), the watch does not repeat it even if tabloids print it.
- **Not advocacy.** The ledgers audit all sides, including the side the user agrees with. A ledger that only audits one's opponents is a weapon, not a record.
- **Not a substitute for reporting.** It synthesizes published material under source discipline. It does not generate facts, and its state file should never be cited as a source.
- **Not permanent.** Every watch carries a stop condition from day one. A watch without an exit becomes surveillance of a subject that has stopped being news.

## Pitfalls (failure modes this process prevents)
- Re-reporting baseline facts as breaking news.
- Treating syndication as corroboration, or a summary as a statement.
- Repeating a baseline error for months because it was "established."
- Merging near-duplicate bills, cases, or people.
- Auditing only one side's piggybacking.
- Hunting evidence for a prediction and filing the contrary evidence under silence.
- Noticing the money or the piggybacking only in retrospect, when the ledger can no longer be reconstructed.
- Watching forever: no exit, no final report, attention spent on a story that ended months ago.

## Test evidence

**Test 1 — a fatal assault case in New York (Dec 4–31, 2026; watch still running).** A supplied research-mode report served as the baseline (authoritative as of 9:30 AM, Dec 4). Modules: Proceedings, Money, Piggyback. In 27 daily runs the watch: caught and corrected two baseline errors (a misdated official statement; a wrong age repeated from early reporting); kept three accused persons' cases separate through indictment, release, and charge reductions; logged 18 piggyback entries (legislation named for the victim, executive orders, funds, earmarks), of which the largest — a $25M fund and a $350M infrastructure program — failed the relabel test as pre-existing commitments; tracked a ~$13M fundraiser's governance (single individual controller, no independent trustee, no payout figure ever reported — the absence logged as a finding); and recorded a coverage prediction on Dec 22, to be scored at court milestones on Jan 11 and Feb 8, 2027. The stop condition was suspended by the user through the Feb 8 milestone, exercising component 6's suspension rule. Scoring of the prediction and the final report are pending.

**Test 2 — a federal agent charged with murder in Minneapolis (begun Dec 31, 2026; in progress).** No research document existed, so this test exercises baseline *construction* from primary reporting (a criminal complaint's video-synced timeline, court reporting, official statements) with the baseline versioned from birth. Modules: Proceedings, Claims, Piggyback — the Claims module's first task is capturing the responsible agency's original public statements verbatim and logging them against the complaint's timeline. One prediction is on record (custody coverage will be framed as administration defiance although the baseline shows the prosecuting state had not yet requested federal or interstate assistance), with disconfirming evidence specified in advance. Results will be added here as the watch runs.

*More use cases will be added as they are run; the module list in particular is expected to grow.*
