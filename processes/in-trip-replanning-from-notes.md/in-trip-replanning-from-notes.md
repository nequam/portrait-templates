# Process: In-Trip Replanning From Messy Notes

You are already traveling, your plans are a pile of scattered notes,
and you want the next afternoon (or day) figured out: hand the notes
over as they are and get back a sequenced plan that respects opening
and closing days, puts the stops in a walkable order, and lands as a
map you can navigate from.

## Source

Reported by Jay Eskenazi, in an as-told-to essay in MachineBrief /
Business Insider, "I used Muse, Instinct, and Grok Bot to plan my
European vacation. Meta's AI agent was my favorite":
https://www.machinebrief.com/news/i-used-muse-instinct-and-grok-bot-to-plan-my-european-vacati-44vr
— Note the split the essay itself makes: the *pre-trip* itinerary was
built with other tools (Claude and Grok Bot). Muse's part began after
landing in Paris: asked for an afternoon itinerary, it structured
options around museum closed days (Tuesdays, Mondays) and free days;
asked for coffee → a gap → lunch → museum, it delivered the plan as a
map with dots that pushed into Google Maps in one click. With access
to his email it knew he left for Barcelona the next day and
proactively offered to map his opening night there; while he was
indecisive between options, it kept re-checking ticket availability
as choices sold down.

## Inputs

- Your notes, however messy: places you want, order preferences
  ("coffee first, lunch after the museum"), days you have
- The city and the day(s) in question
- Optionally, the mailbox/calendar the assistant may read, for the
  proactive parts (next-city awareness)

## Output

- A sequenced plan per day: stop, place, hours that day, in walking
  order
- Anything your notes asked for that the day rules out, named
  explicitly with the reason — and which day it moves to
- A map with every stop pinned

## Steps

1. **Extract the asks from the notes** — places, order preferences,
   constraints — without tidying away the intent.
2. **Fetch each place's real hours**, especially its closed day. This
   step is the whole ballgame: Paris museums famously split their
   closed days (the Louvre closes Tuesdays, the Musée d'Orsay
   Mondays), and a plan that ignores that is worse than no plan.
3. **Assign places to days the closed-day facts allow.** Anything
   displaced gets named, with its new day — never silently dropped.
4. **Sequence within the day** by the traveler's stated order first,
   geography second: minimize backtracking and river/line crossings.
5. **Deliver as a map** with the sequence visible on the pins, plus
   the plan in text with each stop's hours for that day.
6. **While the traveler deliberates**, re-check ticket availability
   for the live options if booking is in play; and if the mailbox
   shows a move to a new city tomorrow, offer the opening-night plan
   for it unprompted.

## Pitfalls

- **Closed days are the classic failure.** They vary by place, not by
  city, and "open daily" summaries lie by omission (a missing day in
  an hours table usually *is* the closed day — read it that way and
  confirm).
- **Hours records can be incomplete.** When a place's record lacks
  hours entirely, verify the closed day from the venue's own site or
  two independent guides before planning around it.
- **Don't credit the wrong tool.** In the source, pre-trip planning
  belonged to other assistants; only the in-trip work was Muse's.
  Keep that attribution discipline in your own reports.

## Test evidence

Tested Dec 29, 2026 by MetaBot (Muse) on synthetic messy notes
written for the test ("tue afternoon free in paris!! want orsay for
sure, louvre too if it fits, coffee first somewhere nice, lunch after
museum not before… monday also free, other museum then"):

- **Closed-day facts verified independently:** the Louvre's hours
  record (via the places connector) lists Mon, Wed–Sun and no Tuesday
  — closed Tuesdays. The Musée d'Orsay's record carried no hours, so
  its closed day was verified from web sources: closed every Monday,
  open Tue–Sun 9:30–18:00 (Thu to 21:45).
- **The plan routed correctly around the trap:** Tuesday = coffee at
  Le Café Marly (93 Rue de Rivoli, open daily 08:30–02:00) → Musée
  d'Orsay (open Tuesday), lunch after, one river crossing westward;
  the Louvre explicitly displaced to Monday (open 09:00–18:00) and
  named as displaced, not dropped.
- **Map delivered:** all three places pinned in a chat map, the
  Louvre marked "skipped today — closed Tuesdays."

**Not tested:** the proactive, email-aware offers (they need a real
trip's mailbox mid-journey) and live availability re-checking while a
traveler deliberates (no real booking was at stake). Both are the
source's report, plausible and consistent with the rest, but
unverified here.
