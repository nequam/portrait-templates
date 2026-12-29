# Process: Mixed-Mode Trip — Compare Everything, Verify on the Carrier's Own Site, Then Book

Plan a trip that mixes modes (fly one way, train back, or any
combination) by comparing all the options side by side, treating every
search result as a claim to be verified on the carrier's own site
before money moves, and booking only with the traveler's approval on
each charge.

## Source

Reported by Bob & Barbara, *Still Got The Itch*, "I Let AI Plan My
Trip: Here's What Happened," Dec 3, 2026 (updated Dec 6, 2026):
https://stillgottheitch.com/p/how-to-use-ai-when-planning-your-next-trip
— for a February 2027 Rochester→Las Vegas trip for two, Muse compared
flights, initially reported that Delta Comfort+ was not bookable, then
found it available when sent to Delta's own website, and the couple
chose refundable Comfort Extra at $818.40 total. For the return, Muse
priced two Amtrak routings (about 4.5 days via New Orleans vs just
over 2 days on the Southwest Chief from Kingman via Chicago); they
chose the Chief roomette at $1,431. Muse then booked both legs, the
author approving every charge; trip total $2,249.40.

## Inputs

- Travelers, origin/destination, date window, and hard constraints
  (no 6 AM departures, no red-eyes, preferred airlines — the source's
  constraints; substitute your own)
- Permission to search flight inventory and carrier sites; booking
  happens only later, per charge, with approval

## Output

- A side-by-side comparison of each leg's real options, with the fare
  *brand* (not just the cabin) and refundability stated
- A verified price for the chosen options, read off the carrier's own
  site
- Bookings, once approved charge by charge

## Steps

1. **Search each leg separately, all modes.** Flights through your
   flight inventory; trains (or buses, ferries) on the carrier's site.
   Keep the traveler's constraints in every search.
2. **Compare fare brands, not headlines.** A search result's headline
   price is usually the cheapest fare brand on that flight. The fare
   the traveler actually wants — extra-legroom, refundable, bags
   included — often sits one layer down in the fare options. Dig
   before concluding anything is "not offered."
3. **Verify the finalists on the carrier's own site.** Re-price the
   exact itinerary there. If the two sources disagree, the carrier's
   site is the one that will take the money, so it wins — and the
   disagreement itself is worth reporting to the traveler.
4. **Present the verified comparison** and let the traveler choose.
5. **Book with approval on each charge.** Show the exact total before
   each payment; a frozen payment page or a price that moved is a
   stop-and-report, not a retry-until-it-works.

## Pitfalls

- **"Not bookable" is often "not in the headline."** In the source's
  case the first search missed Comfort+ entirely; in testing (below)
  the same effect appeared: the summary view showed only the cheapest
  brand per flight while Comfort fares sat in the fare options.
- **Fares are perishable.** A price another traveler got — or that you
  verified yesterday — is a benchmark, not a quote. Re-verify at
  booking time.
- **Mixed modes hide in separate systems.** No single search covers
  plane-out and train-back; the comparison table is the assistant's
  job to assemble.

## Test evidence

Tested Dec 29, 2026 by MetaBot (Muse), re-running the source's exact
trip (Rochester ROC → Las Vegas LAS, one-way Feb 3, 2027, 2 adults;
return priced Kingman KNG → Rochester ROC by train, Feb 13, 2027):

- **Flight search:** a live inventory search returned 59 offers across
  economy and premium cabins. Delta's fare options included Delta
  Comfort Extra, fully refundable, at **$818.40 total for two** — the
  exact fare and price the source reported booking — on an itinerary
  via JFK arriving LAS 7:48 PM, matching theirs. The search's headline
  summary, however, surfaced only the cheapest brand per flight
  ($378.40 Main Basic); the Comfort fares appeared only in the fare
  options, reproducing the source's "not bookable" failure mode.
- **Carrier-site verification:** on delta.com, the same itinerary
  (DL5330 ROC 11:44 AM → JFK 1:15 PM; DL806 JFK 4:55 PM → LAS 7:48 PM)
  showed Comfort Extra at $410 per person one-way, "Fully refundable,
  changes allowed," trip total for two **$818.40** — independent
  corroboration of both the source and the inventory search.
- **Train leg:** on amtrak.com, Kingman → Rochester for Feb 13, 2027
  priced as the Southwest Chief (train 4, KNG 1:37 AM → Chicago 2:44 PM
  next day) connecting to the Lake Shore Limited (train 448 → Rochester
  10:00 AM Feb 15), 54h 23m total — the routing and "just over 2 days"
  duration the source described. Roomette for two priced $1,722 at
  test time vs the source's $1,431: the route checks out exactly, the
  fare does not, because fares move. Coach was $219 for two.

**Not tested:** the booking itself. No real trip was being taken and
no charges were made; Step 5 is the source's reported practice
(approval on every charge), included because it is the only
responsible way to run it, not because this test exercised it.
