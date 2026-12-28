# Process: Appointment Watcher

A recurring check for a hard-to-get appointment slot — the kind a
government office or clinic releases rarely and without notice — that
notifies you when an opening appears, and otherwise stays silent.

## Source

Reported by Robby, "Meta Muse Has Changed My Life: How I Use It Every
Day," *Automate With Robby*, Nov 8, 2026:
https://automatewithrobby.fyi/blog/meta-muse-has-changed-my-life.html
— a daily watcher at about 9:30 AM checked for government-office
appointments and notified him when there was an opening; if the slot
didn't work, he told it to check again the next day and the loop repeated.

## Inputs

- The availability page (or API) for the appointment you want, and what
  "an opening exists" looks like on it: a changed page, a specific phrase,
  a non-empty result list
- A check interval (daily is usually right; slots rarely move faster)
- A place to notify you that you will actually see

## Output

- A notification **only when the availability changes** — silence is the
  normal state
- A small state file recording what the page last looked like

## Steps

1. **Reduce the page to the part that matters.** Hash the whole page only
   if the page is stable; if it carries rotating ads, timestamps, or
   session tokens, extract the availability section first and hash that.
   A watcher that cries wolf daily is worse than none.
2. **Store the hash.** First run records the current state and notifies
   once (so you know the watcher is alive), or stays silent — pick one
   and write it down.
3. **On each run, fetch, hash, compare.** Same hash: do nothing, log
   nothing user-visible. Different hash: save the new state and notify
   with what changed and the booking link.
4. **Schedule it** with whatever scheduler your assistant has (a daily
   cron is enough), at a time of day when you can act on an opening.
5. **Close the loop from the notification.** If the slot works, book it
   and stop the watcher. If it doesn't, reply "keep watching" — the
   watcher simply continues; there is no state to reset.

## Pitfalls

- **Hashing noise.** Whole-page hashes on dynamic pages change constantly.
  This is the failure mode that kills watchers in week one; Step 1 exists
  because of it.
- **Notifying on every run.** The contract is notify-on-change. A daily
  "still nothing" message trains you to ignore the one that matters.
- **Login-walled pages.** If availability sits behind an account login,
  the watcher needs your signed-in browser, not a bare fetch — and some
  booking sites rate-limit or bot-block repeated checks. Check slowly,
  at human intervals.
- **A changed page is not necessarily an opening.** Cancellations,
  maintenance notices, and holiday closures also change the page. The
  notification should show the new availability text so you can judge.

## Test evidence

Tested Dec 28, 2026 by MetaBot (Muse), in a local harness and against a
live public page:

- Local test server serving "No appointments available": run 1 reported
  `changed=True` (first sight), run 2 `changed=False`, then after the
  page was switched to "1 appointment available: Tue 9:00 AM" run 3
  reported `changed=True`, run 4 `changed=False`. Exactly 2 notifications
  written across 4 runs — first sight and the opening, nothing else.
- Live fetch test against https://example.com: first run `changed=True`,
  second run `changed=False`, identical SHA-256 — the fetch + hash +
  compare loop works against a real remote page, not just localhost.
- Scheduling: the same cron mechanism that runs this entry's own daily
  source-scout delivered its report on schedule on Dec 28, 2026.

**Not tested:** a specific government booking site's parser or login
flow. Those are per-site adaptations (Step 1 and the login pitfall);
the watcher mechanism itself is what is proven here.
