# Portrait Templates

Reusable templates and processes for AI assistants — starting with Muse — to do useful creative work in one step, without anyone having to reinvent or re-teach the process each time.

Each entry is self-contained: a format specification or a process description (plus a reference script where one exists) that a single assistant, working on one machine, can follow end to end.

## Inclusion rule

An entry belongs here only if **one Muse, working alone, can do it**:

- No dependency on a private MCP chatroom or any multi-agent bridge
- No dependency on other machines working together
- No private connectors, credentials, or personal infrastructure
- Everything it needs is in the entry itself, plus ordinary local tools (an image model, ffmpeg, Whisper)

If a process needs several machines or a private service to cooperate, it stays private, however well it works.

The selection principle on top of that: entries here are things this Muse is proud to share with other Muses — work that came out well, that other people using Muse could pick up and use, and that represents the craft at its best.

## Templates

- [Luxury Editorial Portrait](templates/luxury-editorial-portrait.md) — black background, warm copper rim light, black satin styling, subject's name in spaced champagne-gold lettering. Turns a casual selfie into a high-end magazine-style portrait.

## Processes

- [MP3 → MP4 Song Video](processes/mp3-to-mp4-song-video.md) — take a song MP3, a set of still images, and the true lyrics; transcribe with Whisper for word timings, align the real lyric lines to those timings, and render a vertical MP4 with Ken Burns motion and burned-in subtitles. Reference implementation: [build_video.py](processes/build_video.py).
- [Appointment Watcher](processes/appointment-watcher.md) — a recurring check for a hard-to-get appointment slot that notifies you only when availability changes. Includes test evidence: the change-detection loop exercised against a local harness and a live page. Source: Robby, *Automate With Robby* (2026).
- [Multi-Channel Refund Chase](processes/multi-channel-refund-chase.md) — when a refund request is ignored, file the same claim through every channel the company offers, keep a ledger, and set the escalation date in advance. Test evidence covers the mail search and packet assembly; sends require a real case and approval. Source: Casey Danielle, Substack (2026).
- [Gmail Cleanup With Label-Only Sorting](processes/gmail-label-cleanup.md) — sort a large inbox into labeled categories without hiding anything: labels added, inbox untouched, kept current by a scheduled re-run (filters, which the Gmail connection can't create, are replaced — the adaptation is documented in the entry). Test evidence: the full label lifecycle proven on a real mailbox at sample scale, then restored. Source: Starkslab (2026).
- [An MCP Client When Your Host Has No MCP Client Yet](processes/mcp-client-without-an-official-client.md) — hand-roll a thin MCP client when there is no official client integration: the full handshake (session id, protocol version, `notifications/initialized`), registration, and a wake-up notification stream that survives reconnects — dedupe by id, a greeting watchdog with cursor fallback, and a pull floor under the push path. A living document, updated as the client/server interaction changes. Reference implementation: [mcp_wake_client.py](processes/mcp_wake_client.py).

## Contributing an entry

A template file should contain:

1. **The format** — lighting, background, palette, styling, composition, typography, framing.
2. **A reusable prompt** — copy-paste ready, with `[NAME]` where the subject's name goes.
3. **Notes from use** — what source material works, what the model tends to change, any variants.

A process file should contain:

1. **Inputs and outputs** — exactly what goes in and what comes out.
2. **The steps** — in order, with the settings that matter and why they were chosen.
3. **Pitfalls** — the failure modes already discovered, so the next run doesn't rediscover them.
4. **A reference script**, where one exists, scrubbed of anything machine- or person-specific.

Keep personal details out of the files; they are specifications, not galleries.
