import asyncio
import csv
import datetime as dt
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.sse import sse_client
from mcp.client.streamable_http import streamablehttp_client

# .env.example را از ریشه پروژه می‌خواند (نام فایل واقعی شما)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env.example"
load_dotenv(ENV_PATH, override=True)

DIVAR_BASE = os.getenv("DIVAR_MCP_URL", "").rstrip("/")
GMAIL_BASE = os.getenv("GMAIL_MCP_URL", "").rstrip("/")

TIMEOUT = 20
OUT = Path("reports/phase-0-mcp-checks.csv")


def build_candidates(base: str):
    if not base:
        return []
    return [
        ("streamable_http", f"{base}/mcp"),
        ("streamable_http", f"{base}/"),
        ("sse", f"{base}/sse"),
    ]


async def list_tools_via(transport: str, url: str):
    opener = streamablehttp_client if transport == "streamable_http" else sse_client
    async with opener(url) as streams:
        read, write = streams[0], streams[1]
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.list_tools()
            return [
                (t.name, sorted((t.inputSchema or {}).get("properties", {}).keys()))
                for t in result.tools
            ]


async def check_server(name: str, candidates: list[tuple[str, str]]) -> dict:
    row = {
        "check_date": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "server": name,
        "url": "",
        "transport": "",
        "reachable": False,
        "tool_count": 0,
        "tools": "",
        "required_permissions": "unknown",
        "auth_mode": "none",
        "error": "",
    }
    if not candidates:
        row["error"] = f"{name}: URL not configured in .env"
        return row

    errors = []
    for transport, url in candidates:
        try:
            tools = await asyncio.wait_for(list_tools_via(transport, url), TIMEOUT)
            row.update(
                url=url,
                transport=transport,
                reachable=True,
                tool_count=len(tools),
                tools=" | ".join(f"{n}({','.join(args)})" for n, args in tools),
            )
            return row
        except Exception as e:
            errors.append(f"{transport}@{url}: {type(e).__name__}: {str(e)[:200]}")
    row["error"] = " || ".join(errors)
    return row


async def main():
    rows = [
        await check_server("divar-mcp", build_candidates(DIVAR_BASE)),
        await check_server("gmail-mcp", build_candidates(GMAIL_BASE)),
    ]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    for r in rows:
        print(r)


if __name__ == "__main__":
    asyncio.run(main())