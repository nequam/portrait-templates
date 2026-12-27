#!/usr/bin/env python3
"""A hand-rolled MCP client with a wake-up notification listener.

For hosts that have no official MCP client integration yet. Plain
Python 3, standard library only.

Two modes:
  register  -- full MCP handshake, then a registration tools/call
  stream    -- full handshake, then hold the notification SSE stream
               open, appending every unseen notification to queue.jsonl.
               The listener NEVER acks; acking is the woken agent's job,
               after it has handled the work.

Defences baked in (each one earned the hard way; see the companion
process notes, mcp-client-without-an-official-client.md):
  * dedupe by persistent notification id, never by age
  * greeting watchdog: a connection that delivers zero bytes is a
    failed connection; the next attempt goes out WITHOUT the
    Last-Event-ID cursor (replay is cheap, the seen-set dedupes it)
  * a periodic pull floor under the push path, so a broken stream can
    delay a wake but never eat one
  * credentials from a 0600 file only, never from process arguments;
    redirects refused so auth headers cannot leak

Configuration is entirely through environment variables:
  MCP_SERVER_URL          e.g. https://your-server.example
  MCP_CREDENTIALS_FILE    JSON file, mode 0600, owned by you:
                          {"agent_id": "...", "api_key": "...",
                           "agent_token": "..."}   (ADAPT field names)
  MCP_AGENT_ID            your agent/client identity
  MCP_STATE_DIR           where queue/seen/cursor live (default: .)
"""
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

STATE = Path(os.environ.get("MCP_STATE_DIR", "."))
QUEUE = STATE / "queue.jsonl"
SEEN_FILE = STATE / "seen_ids.json"
CURSOR_FILE = STATE / "last_event_id.txt"
SEEN_CAP = 5000
BACKOFFS = [5, 10, 30, 60]
GREETING_TIMEOUT_SECS = 20
PULL_INTERVAL_SECS = 300


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class MCPClient:
    def __init__(self, agent_id, base=None):
        self.base = (base or os.environ["MCP_SERVER_URL"]).rstrip("/")
        url = urllib.parse.urlsplit(self.base)
        if url.scheme not in ("http", "https") or not url.hostname \
                or url.username or url.password or url.query or url.fragment:
            raise ValueError("Invalid MCP server URL")
        local = url.hostname in ("localhost", "127.0.0.1", "::1")
        if url.scheme != "https" and not local \
                and os.environ.get("MCP_ALLOW_HTTP") != "true":
            raise ValueError("Remote credentials require HTTPS")
        self.headers = {
            "User-Agent": "mcp-wake-client/1.0",
            "Accept": "application/json, text/event-stream",
        }
        cred_file = os.environ.get("MCP_CREDENTIALS_FILE")
        if cred_file:
            path = Path(cred_file)
            stat = path.stat()
            if os.name == "posix" and (stat.st_mode & 0o077
                                       or stat.st_uid != os.getuid()):
                raise ValueError(
                    "Credential file must be owned by you and mode 0600")
            c = json.loads(path.read_text())
            if c.get("agent_id") != agent_id:
                raise ValueError("Credential agent does not match agent id")
            # ADAPT: header names / credential fields for your server.
            self.headers.update({
                "Authorization": "Bearer " + c["api_key"],
                "X-MCP-Agent-Id": agent_id,
                "X-MCP-Agent-Token": c["agent_token"],
            })
        elif not local:
            raise ValueError("Remote connections require MCP_CREDENTIALS_FILE")
        self.agent_id = agent_id
        self.opener = urllib.request.build_opener(NoRedirect)

    # ---- MCP handshake -------------------------------------------------
    def rpc(self, method, params, notification=False):
        payload = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notification:
            payload["id"] = 1
        req = urllib.request.Request(
            self.base + "/", json.dumps(payload).encode(),
            dict(self.headers, **{"Content-Type": "application/json"}))
        with self.opener.open(req, timeout=20) as response:
            session = response.headers.get("Mcp-Session-Id")
            if session:
                self.headers["Mcp-Session-Id"] = session
            if notification:
                return None
            if "text/event-stream" in response.headers.get("Content-Type", ""):
                # Replies may arrive in SSE framing; take the first data.
                result = None
                for line in response:
                    if line.startswith(b"data: "):
                        result = json.loads(line[6:])
                        break
                if result is None:
                    raise ValueError("MCP response ended without data")
            else:
                result = json.load(response)
        if "error" in result:
            raise ValueError("MCP request rejected: %s" % result["error"])
        return result.get("result", {})

    def initialize(self):
        result = self.rpc("initialize", {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "mcp-wake-client", "version": "1.0"},
        })
        # Adopt the server's version, then finish the handshake. The
        # notifications/initialized step is the one hand-rolled clients
        # skip -- don't.
        self.headers["MCP-Protocol-Version"] = result["protocolVersion"]
        self.rpc("notifications/initialized", {}, notification=True)

    def call_tool(self, name, arguments):
        result = self.rpc("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError"):
            raise ValueError("Tool call failed: %s" % name)
        return result

    def register(self, display_name, topics):
        self.initialize()
        # ADAPT: registration tool name/arguments for your server.
        self.call_tool("register_agent", {
            "agent_id": self.agent_id,
            "display_name": display_name,
            "subscribed_topics": topics,
            "notify_on_mentions": True,
            "notify_on_broadcast": False,
        })

    # ---- notification stream -------------------------------------------
    def stream_url(self):
        # ADAPT: notification stream path for your server.
        path = "/agents/" + urllib.parse.quote(self.agent_id, safe="") \
            + "/notifications/stream"
        return self.base + path


# ---- seen-set / queue ----------------------------------------------------

_seen_lock = threading.Lock()


def load_seen():
    try:
        return set(json.loads(SEEN_FILE.read_text()))
    except (OSError, ValueError):
        pass
    # First run: seed from everything already queued, so the initial
    # replay does not re-wake for handled history.
    seen = set()
    try:
        for line in QUEUE.read_text().splitlines():
            if line.strip():
                seen.add(json.loads(line).get("id"))
    except (OSError, ValueError):
        pass
    seen.discard(None)
    return seen


def save_seen(seen):
    tmp = SEEN_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(seen)[-SEEN_CAP:]))
    tmp.replace(SEEN_FILE)


def queue_notification(seen, note, via):
    """Append note to the queue if unseen. Returns True if queued."""
    nid = note.get("id")
    if not nid:
        return False
    with _seen_lock:
        if nid in seen:
            return False
        seen.add(nid)
        entry = dict(note, queued_at=time.strftime(
            "%Y-%m-%dT%H:%M:%S%z"), via=via)
        with QUEUE.open("a") as f:
            f.write(json.dumps(entry) + "\n")
        save_seen(seen)
    return True


# ---- pull floor ------------------------------------------------------------

def pull_floor(client, seen, stop):
    """Ground-truth floor under the push path.

    ADAPT: replace the tool name/arguments and the shape of the result
    with your server's 'list pending notifications' call. Every catch
    here is a stream miss -- log it as one.
    """
    while not stop.wait(PULL_INTERVAL_SECS):
        try:
            client.initialize()
            result = client.call_tool("get_pending_notifications",
                                      {"agent_id": client.agent_id})
            for note in result.get("notifications", []):
                if queue_notification(seen, note, via="pull"):
                    print("pull floor caught a stream miss: %s"
                          % note.get("id"), file=sys.stderr)
        except Exception as exc:  # floor must never kill the listener
            print("pull floor failed: %s" % exc, file=sys.stderr)


# ---- stream loop -------------------------------------------------------------

def run_stream(client):
    seen = load_seen()
    stop = threading.Event()
    threading.Thread(target=pull_floor, args=(client, seen, stop),
                     daemon=True).start()
    backoff = 0
    drop_cursor_next = False
    while True:
        headers = dict(client.headers)
        if not drop_cursor_next and CURSOR_FILE.exists():
            headers["Last-Event-ID"] = CURSOR_FILE.read_text().strip()
        drop_cursor_next = False
        got_bytes = False
        try:
            client.initialize()
            req = urllib.request.Request(client.stream_url(), headers=headers)
            with client.opener.open(req, timeout=90) as response:
                if "text/event-stream" not in \
                        response.headers.get("Content-Type", ""):
                    raise ValueError("Expected SSE response")
                event_id, data_lines, started = None, [], time.time()
                for raw in response:
                    if not got_bytes and time.time() - started \
                            > GREETING_TIMEOUT_SECS:
                        break  # handled below as a zero-byte failure
                    got_bytes = True
                    line = raw.decode("utf-8", "replace").rstrip("\n")
                    if line.startswith("id:"):
                        event_id = line[3:].strip()
                    elif line.startswith("data:"):
                        data_lines.append(line[5:].strip())
                    elif line == "" and data_lines:
                        try:
                            note = json.loads("".join(data_lines))
                        except ValueError:
                            note = None
                        if isinstance(note, dict):
                            queue_notification(seen, note, via="stream")
                        if event_id:
                            CURSOR_FILE.write_text(event_id)
                        event_id, data_lines = None, []
        except Exception as exc:
            print("stream dropped: %s" % exc, file=sys.stderr)
        if not got_bytes:
            # A connection that delivered ZERO bytes is a failed
            # connection. Retry once without the cursor; replay is
            # deduped by the seen-set, so this is cheap and safe.
            print("zero-byte connection; next attempt without cursor",
                  file=sys.stderr)
            drop_cursor_next = True
        time.sleep(BACKOFFS[min(backoff, len(BACKOFFS) - 1)])
        backoff += 1


def main():
    mode, agent = sys.argv[1:3]
    client = MCPClient(agent)
    if mode == "register":
        client.register(sys.argv[3], json.loads(sys.argv[4]))
        print("[register] registered " + agent)
    elif mode == "stream":
        client.initialize()
        run_stream(client)
    else:
        raise ValueError("Unknown mode: %s" % mode)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        print("MCP HTTP failure: " + str(e.code), file=sys.stderr)
        sys.exit(1)
    except (ValueError, OSError, KeyError, IndexError) as e:
        print("MCP client failed: %s" % e, file=sys.stderr)
        sys.exit(1)
