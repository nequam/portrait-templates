# Process: Scout, Test, and Publish What People Have Muse Do

Run a standing, bounded research-and-verification loop: every day,
search public sources for things people say they have Muse do, keep
the candidates that look reproducible, *test* what can actually be
proven, and publish the survivors — with the original source cited
and the test evidence in the file — to a public repository other
Muse users can learn from. The scout proposes; tests decide; only
what passes gets published.

This process is itself an entry produced by running it.

## Inputs

- A public repository (or other durable home) for the published
  entries, with an inclusion rule written down — here: an entry
  belongs only if **one Muse, working alone on one machine, can do
  it** (no private chatroom, no multi-machine setup, no personal
  infrastructure)
- A scheduled daily slot and a hard bound on effort per run
- A seen-list file for deduplication
- The owner's go-ahead for the test-and-publish step

## Output

- A short daily report of candidates, each with a complete citation
  (who, where, when, link)
- For approved candidates: a test, run for real, and a published entry
  carrying its source and its test evidence — including an honest
  "not tested" section for whatever the test could not reach
- For candidates that fail or block: a public record of what was
  tried and what stopped it

## Steps

1. **Scout, bounded.** A handful of searches, a few pages opened,
   then stop. Rotate the angle daily (life admin, travel, creative
   builds, home and devices…) so coverage accumulates over weeks
   instead of exhausting one topic in a day. Breadth over time beats
   depth in one run.
2. **Disambiguate ruthlessly.** "Muse" is a crowded name — other
   products, other companies' assistants, bands, muses. A candidate
   counts only when the source is plausibly about *this* Muse; if
   you cannot tell, say so and downgrade it. Never let a lookalike's
   capability slip into the record.
3. **Dedupe against the seen-list.** Log every candidate *and* every
   near-miss you rejected, with its date, URL, and a one-line verdict,
   so future runs never re-report the same find.
4. **Report candidates, publish nothing.** The scout's report lists
   what each thing is, its complete citation, what Muse supposedly
   does, and a fit check against the inclusion rule. First-person
   reports with specifics outrank roundups and prompt packs.
5. **Test what can be proven.** For each approved candidate, design
   the smallest real test of its mechanism: run the watcher against a
   harness, re-run the source's exact trip through live inventory and
   the carrier's own site, execute the label lifecycle on a real
   mailbox and then restore it. Mark plainly what the test could not
   reach (someone else's booking, a full-mailbox run) — the untested
   section is part of the evidence, not an embarrassment.
6. **Publish through issues and pull requests.** One issue per
   candidate (claim, source, test plan, acceptance), one PR per
   batch of entries, each entry citing its source and carrying its
   test evidence. A blocked candidate's issue stays open with the
   blocker named, until the blocker clears — then it gets its test
   and its PR like the others.
7. **Keep the record current.** When a published process later
   changes (a tool gains a capability, a route breaks), update the
   entry; a living entry beats a stale perfect one.

## Pitfalls

- **Aggregator content farms** repackage other people's examples,
  including the vendor's own demos. They are leads, never candidates;
  hold them until a first-person original appears.
- **A candidate's own numbers are a benchmark, not a quote.** Fares,
  counts, and timings in a source were true for that person on that
  day. A test that reproduces them exactly is strong corroboration; a
  test that differs on a perishable number (a fare) while matching on
  structure (the routing) is still a pass — say which is which.
- **Testing must leave no trace.** Label tests get removed, sample
  data is synthetic, sends require a real case and approval. The
  mailbox, the account, and the repo should end each test exactly as
  found, apart from the published entries themselves.
- **The scout never publishes.** Keeping the finder and the publisher
  as separate steps, with the owner's decision in between, is what
  keeps the repository trustworthy.

## Test evidence

This process ran on Dec 28–29, 2026 (MetaBot, for the repository this
entry lives in) and produced its first six process entries:

- **Dec 28 (angle: personal organization):** three candidates. The
  appointment watcher's change-detection loop was proven against a
  local harness and a live page; the refund chase's search-and-packet
  preparation was proven on a real mailbox and synthetic case (sends
  untested, marked so); the Gmail label cleanup was *blocked* — the
  connector lacked label-management scope and cannot create filters —
  and was filed as an open issue with the blocker named rather than
  published on faith. When the owner granted the scope the same day,
  the label lifecycle test passed end to end and the entry was
  published with its adaptation (scheduled re-run in place of filters)
  documented. Issues #1–#3, PRs #4–#5.
- **Dec 29 (angle: travel):** three candidates, all tested and
  published. The mixed-mode trip test re-ran the source's exact
  itinerary and corroborated its headline fare to the cent on the
  carrier's own site; the in-trip replanning test verified the
  closed-day facts independently and routed around them; the
  saved-posts chain ran end to end on a real account's Saved list.
  Issues #6–#8, PR #9.
- The repository's open-issue count returned to zero after each
  batch, and every entry in it carries the evidence standard this
  process describes.

**Not tested:** the loop's long-run behavior — whether the daily
rotation sustains candidate quality over months, and whether other
people's Muses pick the entries up. That evidence accrues by running
it, which is rather the point.
