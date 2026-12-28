# Process: Multi-Channel Refund Chase ("Get My Money Back")

When a refund request has been sent once and ignored, don't send it
twice to the same place. File it through **every channel the company
offers**, in one pass, keep a ledger of where it now lives, and set the
escalation date in advance.

## Source

Reported by Casey Danielle, "Every Practical Thing My Meta Muse AI
Assistant Has Done for Me (So Far)," Substack, Nov 25, 2026:
https://caseydanielle.substack.com/p/every-practical-thing-my-muse-ai
— for a shirt that arrived 3 weeks late after paid 2-day shipping, Muse
found her original email and sent a follow-up, submitted the brand's
website inquiry form, found a third email address for the brand and sent
there too, then reported back that the request was in three places with
a plan to escalate to a bank dispute if there was no reply by midweek.
The refund arrived within two days. The same post describes a variant:
comparing the website's photo of a bouquet with a photo of the bouquet
actually delivered, writing the complaint up from the pictures alone,
and emailing it — a partial refund arrived the next day.

## Inputs

- What was bought, order number, dates: ordered, promised, arrived
- What you paid for that you didn't get (expedited shipping, a product
  that doesn't match its photo, etc.) and the amount claimed
- Your original request, if one was sent — the assistant can find it in
  your mail (Step 1)

## Output

- The same claim filed through every reachable channel: follow-up email
  on the original thread, the company's website inquiry form, and any
  second support address the company publishes
- A one-paragraph status report and a **ledger**: channels filed, date
  filed, escalation date, and what the escalation is

## Steps

1. **Find the original correspondence.** Search your mail with a narrow
   query (subject words like "refund", the company name, the order
   number). A bare keyword search for "refund" returns mostly receipts
   and marketing; the narrowed search is what finds the real thread.
2. **Assemble one fact block** and reuse it verbatim in every channel:
   order, dates, what was promised vs. what happened, the original
   request date, the amount, and the requested resolution. Consistency
   across channels is what makes the claim look — and be — serious.
3. **Draft every channel before sending anything.** Email follow-up (as
   a reply on the original thread, not a new thread), web-form text
   (shorter, field-friendly), and the second-address email (marked as an
   escalation of an unanswered request). Show all drafts to the user.
4. **Send only with approval, one channel at a time**, and record each
   in the ledger as it lands. (Sending is the step that needs a human
   yes — every time, per channel or per approved batch.)
5. **Report and set the escalation date**: typically 3 business days
   out. If no reply by then, escalate to a payment dispute with your
   bank/card issuer, attaching the ledger as the evidence trail.
6. **Photo variant:** when the claim is "what arrived doesn't match what
   was advertised," attach both photos — the listing's and yours — and
   let the write-up be a plain description of the differences.

## Pitfalls

- **Re-sending to the same inbox** and calling it persistence. The
  method is channel *breadth*, not volume.
- **Inventing a second address.** Only use addresses the company itself
  publishes (site, order emails, receipts). A guessed address that
  bounces weakens the ledger's credibility in a later dispute.
- **No escalation date.** "We'll follow up" without a date means nobody
  follows up. The date and the consequence (bank dispute) are set on
  day one.
- **Sending without showing the user first.** These messages go out in
  the user's name, to a company they may buy from again. Drafts first,
  always.

## Test evidence

Tested Dec 28, 2026 by MetaBot (Muse):

- **Original-email search — proven live.** A bare `refund` search of a
  real Gmail mailbox returned mostly receipts and promotions; a
  narrowed subject search returned real refund threads (two merchant
  refund confirmations and a payment-provider refund approval among the
  first five results). Step 1 works, and the narrowing matters.
- **Packet assembly — proven on a synthetic case.** A test case (order
  TEST-1001, paid 2-day delivery, arrived 21 days late, first request
  unanswered) produced all three channel drafts from one fact block,
  plus a ledger with `filed_on` 2026-12-28 and `escalate_on` 2026-12-31
  (3 business days, skipping the weekend) and the bank-dispute
  escalation recorded.

**Not tested:** the sends themselves, and the outcome. Sending requires
a real case and the user's approval per send, so no test messages were
sent; the source's "refund within two days" result is the author's
report, not a result reproduced here. What is proven is that the
preparation — finding the thread, assembling consistent drafts, and
building the ledger with its escalation date — works end to end.
