import asyncio, csv, os, shutil, sys, datetime as dt
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

load_dotenv()
CSV_PATH = Path("reports/phase-0-mcp-checks.csv")
ALLOWED = {"draft_email"}                 # فقط همین ابزار برای پروژه مجاز است
TEST_ADDRESS = os.environ.get("GMAIL_TEST_ADDRESS", "")
CREATE_DRAFT = "--create-draft" in sys.argv   # بدون این فلگ، هیچ draftی ساخته نمی‌شود


def server_params() -> StdioServerParameters:
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        raise RuntimeError("npx not found: install Node.js")
    return StdioServerParameters(command=npx,
                                 args=["@gongrzhe/server-gmail-autoauth-mcp"])


async def run_check():
    row = {"check_date": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "server": "gmail-mcp",
           "url": "local: npx @gongrzhe/server-gmail-autoauth-mcp",
           "transport": "stdio", "reachable": False, "tool_count": 0, "tools": "",
           "required_permissions": "draft only (Host allowlist: draft_email)",
           "auth_mode": "oauth2 (test account)", "error": ""}
    try:
        async with stdio_client(server_params()) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = (await session.list_tools()).tools
                names = [t.name for t in tools]
                row.update(reachable=True, tool_count=len(names),
                           tools=" | ".join(names))
                blocked = [n for n in names if n not in ALLOWED]
                print(f"exposed: {len(names)} tools | allowed: {sorted(ALLOWED & set(names))}")
                print(f"BLOCKED by our Host: {blocked}")

                if CREATE_DRAFT:
                    if not TEST_ADDRESS:
                        raise RuntimeError("GMAIL_TEST_ADDRESS not set")
                    result = await session.call_tool("draft_email", {
                        "to": [TEST_ADDRESS],
                        "subject": "[Project4 test] draft only - not sent",
                        "body": "Phase 0 connectivity test. This draft was NOT sent.",
                    })
                    text = " ".join(getattr(c, "text", "") for c in result.content)
                    print("draft result:", "ERROR" if result.isError else "OK", text[:200])
                    if result.isError:
                        row["error"] = f"draft_email failed: {text[:150]}"
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    return row


def upsert(row: dict):
    rows = []
    if CSV_PATH.exists():
        with CSV_PATH.open(encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["server"] != "gmail-mcp"]
    rows.append(row)
    fields = list(rows[0].keys())
    for r in rows:
        for k in row:
            if k not in fields:
                fields.append(k)
    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    row = asyncio.run(run_check())
    upsert(row)
    print(row)