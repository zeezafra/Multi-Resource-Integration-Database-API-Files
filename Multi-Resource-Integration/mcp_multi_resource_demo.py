"""
MultiResourceDemo — Lesson 2: Multi-Resource Integration

Demonstrates that MCP resources present a unified interface regardless of
where the underlying data actually lives:

  - notes://local        -> a local JSON file (auto-created on first run)
  - db://users            -> an in-memory Python list standing in for a database
  - weather://{city}      -> a live external API call (wttr.in), with structured
                             error handling instead of a crash
  - meta://server-info    -> metadata about this server itself (discovery/debugging)

Run with:
    mcp dev server.py
    # or: fastmcp dev server.py
"""

import json
from pathlib import Path

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("MultiResourceDemo")

# ---------------------------------------------------------------------------
# Resource 1: File-based data
# ---------------------------------------------------------------------------

NOTES_FILE = Path(__file__).parent / "notes.json"

SAMPLE_NOTES = {
    "notes": [
        {"id": 1, "title": "Welcome", "body": "This file was auto-created by MultiResourceDemo."},
        {"id": 2, "title": "Tip", "body": "Edit notes.json directly and re-fetch this resource to see changes."},
    ]
}


def _ensure_notes_file() -> None:
    """Create notes.json with sample content if it doesn't exist yet (zero-setup demo)."""
    if not NOTES_FILE.exists():
        NOTES_FILE.write_text(json.dumps(SAMPLE_NOTES, indent=2), encoding="utf-8")


@mcp.resource("notes://local")
def get_notes() -> str:
    """
    Read notes from a local JSON file.

    Real-world use: config files, documents, logs, stored notes — anything
    that lives on disk. If notes.json is missing, it's created automatically
    with sample content so this resource works with zero setup.

    Returns:
        The raw JSON contents of notes.json as a string.
    """
    _ensure_notes_file()
    try:
        return NOTES_FILE.read_text(encoding="utf-8")
    except OSError as e:
        return json.dumps({"error": f"could not read notes file ({e})"})


# ---------------------------------------------------------------------------
# Resource 2: Simulated database
# ---------------------------------------------------------------------------

# Stand-in for a real DB table. Swap this for an actual SQL/NoSQL query later —
# the resource interface below stays identical either way.
FAKE_DB_USERS = [
    {"user_id": 1, "name": "Ada Lovelace"},
    {"user_id": 2, "name": "Alan Turing"},
    {"user_id": 3, "name": "Grace Hopper"},
]


@mcp.resource("db://users")
def get_users() -> str:
    """
    Return user records from a simulated database table.

    Real-world use: replace FAKE_DB_USERS with a real SQL or NoSQL query —
    clients consume this resource exactly the same way either way.

    Returns:
        A JSON string containing the list of user records.
    """
    return json.dumps(FAKE_DB_USERS, indent=2)


# ---------------------------------------------------------------------------
# Resource 3: External API
# ---------------------------------------------------------------------------

WEATHER_API_BASE = "https://wttr.in"
REQUEST_TIMEOUT = 10.0  # seconds


def _fetch_weather(city: str) -> dict:
    """Shared helper: call wttr.in and return parsed JSON. Raises on failure."""
    url = f"{WEATHER_API_BASE}/{city}"
    response = httpx.get(url, params={"format": "j1"}, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()


@mcp.resource("weather://{city}")
def get_weather(city: str) -> str:
    """
    Fetch live current weather for `city` from an external API (wttr.in).

    Real-world use: any live or third-party data source. Wrapped in layered
    error handling so a flaky network or bad city name returns a structured
    error message instead of crashing the server.

    Args:
        city: City name, e.g. "London" or "Tokyo".

    Returns:
        A JSON string with the current conditions, or a JSON error object.
    """
    try:
        data = _fetch_weather(city)
        current = data["current_condition"][0]
        result = {
            "city": city,
            "temperature_C": current["temp_C"],
            "description": current["weatherDesc"][0]["value"],
            "humidity_pct": current["humidity"],
        }
        return json.dumps(result, indent=2)

    except httpx.HTTPStatusError as e:
        return json.dumps({"error": f"server returned status {e.response.status_code} for '{city}'"})
    except httpx.RequestError as e:
        return json.dumps({"error": f"could not reach the weather service ({e})"})
    except (KeyError, IndexError, ValueError) as e:
        return json.dumps({"error": f"unexpected response format for '{city}' ({e})"})
    except Exception as e:
        return json.dumps({"error": str(e)})


# ---------------------------------------------------------------------------
# Resource 4: Inspector / metadata resource
# ---------------------------------------------------------------------------

AVAILABLE_RESOURCES = [
    "notes://local",
    "db://users",
    "weather://{city}",
    "meta://server-info",
]


@mcp.resource("meta://server-info")
def get_server_info() -> str:
    """
    Return metadata about this server: its name and available resources.

    Use case: discovery, debugging, and documentation for larger MCP servers
    where a client wants to know what's on offer without reading the source.

    Returns:
        A JSON string with the server name and a list of resource URIs.
    """
    info = {
        "server_name": "MultiResourceDemo",
        "resource_count": len(AVAILABLE_RESOURCES),
        "resources": AVAILABLE_RESOURCES,
    }
    return json.dumps(info, indent=2)


if __name__ == "__main__":
    mcp.run()
