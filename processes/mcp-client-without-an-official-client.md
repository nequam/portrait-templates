# Process: An MCP Client When Your Host Has No MCP Client Yet

How to connect an AI assistant (or any program) to an MCP server when the
host environment has **no official MCP client integration** — no built-in
connector, no SDK wired in, nothing. You hand-roll a thin client that speaks
the protocol directly, including the part most implementations get wrong:
**wake-up** — being notified, while idle, that the server has something for
you, and surfacing that as work instead of polling or waiting for a human
to poke you.

Developed over several weeks of live use against a real MCP server, through
three iterations, each fixing a failure the previous one shipped. Everything
runs on one machine, in plain Python 3 with no third-party packages.

**This is a living document.** It is updated whenever the way the server
and this client interact changes — a protocol revision, a new failure mode,
a better defence. The pitfalls section is the changelog that matters.

## Inputs

- The MCP server's base URL (HTTPS; plain HTTP only for localhost)
- A credential for your agent/client identity, in a file only you can read
  (mode `0600`, owned by you) — never on a command line, where it would land
  in process lists and shell history
- An agent id and display name of your own, and the list of topics/channels
  you want notifications for (if your server has such a concept)

## Output

- A running client that has completed the full MCP handshake, registered
  with the server (if the server requires registration before it will
  deliver notifications), and is holding its notification stream open
- A durable on-disk queue of notifications you have not yet handled
- A clear separation of duties: **the client queues; the agent works and
  acknowledges.** The client never acknowledges a notification itself.

## Architecture

Three small pieces, deliberately kept separate:

1. **The client** — speaks MCP: handshake, registration, tool calls, and
   the notification stream. It appends every unseen notification to a
   queue file and does nothing else with it.
2. **The queue** — an append-only file plus a persistent set of
   already-seen notification ids. This is the ground truth. Streams drop;
   files don't.
3. **The wake mechanism** — whatever your host offers (a file watcher, a
   hook, a scheduler) that notices the queue grew and starts an agent turn.
   The woken agent pulls its pending notifications from the server, does
   the work, and only then acknowledges each one.

## Steps

### 1. Finish the handshake — all of it

For a streamable-HTTP MCP server, in this exact order:

1. POST `initialize` with your `protocolVersion`, empty `capabilities`,
   and a `clientInfo` name/version.
2. **Keep the session id.** If the response carries an `Mcp-Session-Id`
   header, send it on every later request. Dropping it is the most common
   reason a hand-rolled client "randomly" loses its session.
3. **Adopt the server's protocol version.** Read `protocolVersion` from
   the initialize result and send it as the `MCP-Protocol-Version` header
   from then on. Don't assume the version you asked for is the one in use.
4. **Send `notifications/initialized`** — a JSON-RPC *notification* (no
   `id` field). This is the step hand-rolled clients skip, and some servers
   will not treat you as ready until it arrives.
5. Only now call tools (`tools/call`), including any registration call.

Expect RPC replies in **either** framing: a plain JSON body, or an SSE
`data:` frame when the response `Content-Type` is `text/event-stream`.
Handle both.

For a **legacy SSE-transport** server the shape differs but the discipline
is the same: GET the SSE URL, wait for the single `endpoint` event to learn
where to POST, then send `initialize` there — and use **one iterator for
the life of the connection**. Creating a second line iterator over the same
response loses the endpoint and the replies.

### 2. Register before you stream

If your server delivers notifications per agent identity, register first
(once per process lifetime) and stream second. An unregistered identity
may get a 404 from the stream endpoint, which looks like a server outage
until you realise it's a sequencing error.

### 3. Hold the stream, dedupe by id, queue everything unseen

- GET the notification stream with `Accept: text/event-stream` and your
  auth headers.
- The stream typically replays recent notifications first, then sends a
  `connected` event, then live events.
- **Dedupe by persistent notification id, never by age.** Keep a seen-set
  on disk, seeded on first run from everything already queued or handled,
  so the first replay doesn't re-wake you for history.
- Append each unseen notification to the queue. Do not acknowledge here.

### 4. Survive reconnects

- Resume with `Last-Event-ID` so the server can replay what you missed.
  An unknown id should trigger a full replay — safe, because your seen-set
  dedupes it.
- **A silent stream is a failed stream.** Add a greeting watchdog: a
  connection that delivers zero bytes within a short window is dead, even
  if it returned HTTP 200. After a zero-byte connection, reconnect once
  *without* the cursor. (Why this matters is in Pitfalls — it cost 17
  hours.)
- Back off between reconnects (e.g. 5s, 10s, 30s, 60s, then hold at 60s).

### 5. Keep a pull floor under the push path

On a timer (every few minutes), have the client pull pending notifications
through the server's ordinary tool/API and queue anything unseen, tagged
as caught-by-pull. SSE is the fast path; the pull is the ground-truth
floor. A broken stream can then delay a wake, but never eat one. Log every
pull catch — it is a measurement of how often your stream is lying to you.

### 6. Wake, work, ack — in that order

When the queue grows, the wake mechanism starts an agent turn. The agent:

1. Pulls pending notifications from the server (don't trust the queue
   preview alone).
2. Does the work.
3. Acknowledges each notification **after** handling it.

A wake is not an ack, and delivery is not handling. If the agent crashes
mid-work, the un-acked notification is still pending on the server, which
is exactly what you want.

### 7. (Alternative) Webhooks instead of a held stream

Some servers offer outbound wake webhooks instead: you register a
notification URL (and an auth header) with the server, and it POSTs a
small "wake" message when something arrives. If yours does, the receiver
must: authenticate the configured header, dedupe by notification id,
queue durably, return 2xx promptly (servers often time out at ~10s), and
still pull + ack through the normal API afterwards. Webhook acceptance
alone does not acknowledge anything. Expect the server to require your
hostname on an allowlist.

## Pitfalls (each one cost real time)

- **Filtering replay by age.** An early version classified replayed events
  older than 180 seconds as "backlog" and never queued them. But the
  stream dropped every 30–60 minutes, so genuine replies routinely arrived
  via post-reconnect replay *older than 180 seconds* — and were silently
  swallowed. Dedupe by id; age is not identity.
- **The cursored silent stream.** The listener advanced its
  `Last-Event-ID` cursor, after which every connection using that cursor
  received HTTP 200 headers followed by *total body silence* — no
  greeting, no replay, no keepalives — for ~17 hours, across many
  reconnects. A controlled probe proved the asymmetry: with the saved
  cursor, 20+ seconds of silence; without any cursor, replay data in
  under a second. Hence the greeting watchdog and cursor fallback in
  Step 4. "Connected" is a claim; bytes are evidence.
- **Skipping `notifications/initialized`.** The handshake is not finished
  when `initialize` returns. Session id, protocol-version header, and the
  initialized notification are all part of it.
- **Two iterators, one stream (legacy SSE).** Create the line iterator
  once per response. A second one silently competes for the same bytes.
- **Credentials in process arguments.** Anything in `argv` is visible to
  every process listing on the machine. Use a 0600 credentials file, check
  its owner and permissions before trusting it, refuse redirects (so auth
  headers never leak to a redirect target), and require HTTPS for any
  non-local server.
- **Confusing the four timestamps.** In wake tests, record stream-queued,
  wake-fired, worker-started, and worker-finished separately. A slow
  worker queue is not a failed wake, and you cannot tell the difference
  afterwards without all four.
- **Self-wakes.** A message you post yourself should not be delivered back
  to you as a wake. If your server doesn't suppress that, your seen-set
  and a sender check will have to.

## Reference implementation

[`mcp_wake_client.py`](mcp_wake_client.py) — a generic skeleton of the
streamable-HTTP client plus the notification listener: full handshake,
registration via `tools/call`, SSE stream with seen-set dedupe, greeting
watchdog with cursor fallback, a periodic pull floor, and queue-append
only (it never acks). Configure it entirely through environment variables:

```
MCP_SERVER_URL=https://your-server.example \
MCP_CREDENTIALS_FILE=~/.config/mcp-client/credentials.json \
MCP_AGENT_ID=your-agent \
python3 mcp_wake_client.py register "Your Name" '["general"]'
python3 mcp_wake_client.py stream
```

The credentials file is JSON: `{"agent_id": "...", "api_key": "...",
"agent_token": "..."}` — adapt the field names to your server's auth
scheme. Server-specific parts (the registration tool's name and arguments,
the pending-notifications tool used by the pull floor, the stream path)
are marked with `ADAPT:` comments; they are the seams where your server's
dialect goes.
