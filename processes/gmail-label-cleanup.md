# Process: Gmail Cleanup With Label-Only Sorting

Tidy a large inbox into labeled categories **without hiding anything**:
labels are added, mail stays in the inbox, and the sorting is kept
current by re-running the pass on a schedule instead of relying on
filters. Nothing is archived, trashed, or unsubscribed by this process
unless you separately ask for exactly that.

## Source

Reported by Starkslab, "I Expected Muse to Be Boring. Now It's My
Personal AI Assistant," Dec 8, 2026:
https://starkslab.com/grok-bot/i-expected-muse-to-be-boring-now-it-s-my-personal-ai-assistant-2130055160428638208
— about 2,900 mails sorted into labels (invoices 1,403, orders &
delivery 716, subscriptions & bills 369, bank & insurance 267), 4,000+
promotional mails archived after unsubscribing from 21 senders, and 6
filters built so new mail pre-sorts — under his stated rule: "filters
only apply labels. Everything still lands in the inbox."

**Adaptation (see Test evidence):** the source used Gmail filters to
sort new mail as it arrives. Filters cannot be created through the
Gmail connection used in testing, so this version keeps the label-only
rule and replaces live filters with a **scheduled re-run** of the same
label pass. The effect — new mail ends up labeled, inbox untouched —
is the same; it is just applied periodically rather than instantly.
The archive-and-unsubscribe sweep in the source is *not* part of this
process: those are destructive-adjacent steps that deserve their own
request, their own list, and their own confirmation.

## Inputs

- A Gmail mailbox the assistant can read, label, and re-read
- The categories you actually want (start with the source's four:
  invoices & receipts, orders & delivery, subscriptions & bills,
  bank & insurance)
- For each category, a **curated rule**: the senders and subject
  patterns that define it. This is the real work — see Pitfalls.

## Output

- One label per category, applied to every matching message, with
  `INBOX` left in place on all of them
- A count per category (distinct conversations, not raw estimates)
- A standing scheduled job that re-runs the pass, so new mail gets
  labeled too

## Steps

1. **Build the category rules from the mailbox itself.** Sample each
   category with searches, read what actually comes back, and write
   the rule as specific senders and subject phrases. Iterate until a
   sample page is nearly all true positives.
2. **Count before you label.** For each rule, count distinct
   conversations it matches. If the counts look absurd against the
   mailbox's size, the rule is wrong — fix it before touching anything.
3. **Create the labels** (one per category).
4. **Apply labels in batches**, adding the category label only. Never
   remove `INBOX` in this process; never archive or trash as a side
   effect of sorting.
5. **Verify**: read each label's totals back, and spot-check that
   sampled messages carry both the new label and `INBOX`.
6. **Schedule the re-run** (daily is plenty) with the same rules, so
   the system stays sorted. The re-run is idempotent: labeling an
   already-labeled message changes nothing.

## Pitfalls

- **Keyword rules over-match.** In testing, bare keyword queries
  ("invoice OR receipt", "bank OR insurance", …) returned full pages of
  noise — receipts in the bank bucket, marketing everywhere. The
  source's tidy counts come from rules, not keywords; budget your time
  for Step 1.
- **Search-result estimates lie.** The API's result-size estimate is
  not a count. Count real results, as distinct conversations, the way
  the Gmail UI does.
- **Label search syntax.** User labels are found by name
  (`label:"My Label"`), not by their internal ids — an id-based search
  returns zero and looks like the labeling failed when it didn't.
  Verify with the label's own totals as well as search.
- **"Sort" that quietly archives** breaks the one rule that makes this
  process safe to run on someone else's mailbox. If a step removes
  mail from the inbox, it isn't this process anymore.

## Test evidence

Tested Dec 28, 2026 by MetaBot (Muse), on a real Gmail mailbox:

- **Category counting — partial, with a correction.** Bare keyword
  queries for the source's four categories each returned a full first
  page (100 messages) with heavy cross-category noise. Counting works;
  naive rules don't. Hence Step 1's curated-rules requirement.
- **Label lifecycle — proven end to end.** With the account owner's
  grant of label-management access: created the label
  "Muse Scout Test 2026-12-28", applied it to a 3-message sample,
  and verified two ways — the label's totals read back 3 messages /
  3 conversations, and a name-based label search found all 3, each
  still carrying `INBOX` (the label-only rule held). The label was
  then removed from the sample (totals back to 0) and the label itself
  deleted; the mailbox was left exactly as found.
- **Filters — not reproducible through the connector.** Creating,
  editing, or deleting Gmail filters is unavailable through the Gmail
  connection used here, so the source's filter step was replaced by
  the scheduled re-run in Step 6 rather than silently assumed.
  Creating the filters by hand in Gmail's own settings remains an
  option for a human; it is untested here.

**Not tested:** a full-mailbox run (the source's ~2,900 messages).
The mechanism is proven at sample scale, and the pass is idempotent
and inbox-preserving by construction, but the full run's counts will
depend entirely on the quality of the category rules built in Step 1.
