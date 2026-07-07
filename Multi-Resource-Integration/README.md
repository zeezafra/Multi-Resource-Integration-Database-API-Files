# MultiResourceDemo

**Lesson 2 — Multi-Resource Integration: Database, API & Files**

A single FastMCP server that exposes data from four completely different
sources — a local file, an in-memory "database", a live external API, and
the server's own metadata — all through the same MCP resource interface.
The point of the lesson: **MCP doesn't care where data comes from.** A
client reads every resource below the same way, regardless of what's
happening underneath.

---

## Setup

```powershell
# From inside this project folder
python -m venv .venv
.venv\Scripts\Activate.ps1        # PowerShell
# .venv\Scripts\activate.bat      # cmd instead

pip install -r requirements.txt
```

If PowerShell refuses to run the activation script with a "running scripts
is disabled on this system" error, that's an execution-policy issue, not a
venv problem:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then retry activation.

On macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`

## Running the server

```bash
mcp dev server.py
# or: fastmcp dev server.py
```

This opens the MCP Inspector in your browser. The terminal itself is **not
interactive** — you never type resource URIs directly there; everything
happens through the Inspector UI. Check the Inspector sidebar shows
**MultiResourceDemo** as the connected server name before doing anything
else — if it shows a different name, `mcp dev` picked up a script from a
different project folder (see the Windows note below).

> **Windows note:** if the Inspector hangs on "Connecting..." or connects
> and then drops with no error in the terminal, that's a known
> platform-specific bug in the `mcp` Python SDK's stdio transport on some
> Windows/PowerShell setups — not a bug in this script. Try
> `pip install --upgrade mcp` first, and if that doesn't help, run
> `python server.py` standalone to confirm the server itself is fine.

## Resources

| URI | Source | What it returns |
| --- | --- | --- |
| `notes://local` | Local JSON file (`notes.json`) | Contents of the notes file. Auto-created with sample content on first run — zero setup needed. |
| `db://users` | In-memory Python list | A JSON list of user records (`user_id`, `name`), standing in for a real database table. |
| `weather://{city}` | External API (wttr.in) | Live current weather for `city` as JSON, or a structured JSON error object if the request fails. |
| `meta://server-info` | The server itself | Server name and a list of every resource URI it exposes — useful for discovery/debugging. |

All four look identical from the client's perspective in the Inspector's
**Resources** tab — you can't tell a file, a list, and a live HTTP call
apart just by reading the response shape.

## Notes on the wrapped API

- **wttr.in** requires no auth and no API key — good for zero-setup demos.
- No hard rate limit is published, but it's a community-run service; avoid
  hammering it with rapid repeated calls in a demo loop.
- `weather://{city}` uses layered error handling (bad status code vs.
  unreachable host vs. unexpected response shape) so a flaky network call
  never crashes the server — it always returns a JSON error object instead.

## Files

```
multi-resource-demo/
├── server.py          # the MCP server — all four resources
├── notes.json          # auto-created on first run of notes://local
├── requirements.txt
└── README.md
```
