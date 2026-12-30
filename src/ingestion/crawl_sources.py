import csv
import datetime as dt
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

REGISTER = Path("docs/SOURCE_REGISTER.csv")
RAW_DIR = Path("data/raw")
MANIFEST = Path("data/processed/crawl_manifest.jsonl")
UA = "Project4-EduBot/0.1 (educational course project)"
DELAY_S = 5      
TIMEOUT = 30
FIXTURE_STATUSES = {"fixture_self_authored", "fixture_self_captured"}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def route_of(row: dict):
    status = row["permission_status"].strip().lower()
    access = row["access_route"].strip().lower()
    if status == "approved" and access == "crawler":
        return "live"
    if status in FIXTURE_STATUSES and access == "fixture":
        return "fixture"
    return None


def robots_for(client: httpx.Client, url: str, cache: dict) -> RobotFileParser:
    p = urlparse(url)
    root = f"{p.scheme}://{p.netloc}"
    if root not in cache:
        rp = RobotFileParser()
        try:
            r = client.get(root + "/robots.txt")
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except httpx.HTTPError:
            rp.parse([]) 
        cache[root] = rp
    return cache[root]


def extract_meta(content: bytes, fallback_url: str) -> dict:
    soup = BeautifulSoup(content, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else None
    link = soup.find("link", rel="canonical")
    canonical = link["href"] if link and link.get("href") else fallback_url
    gen = soup.find("meta", attrs={"name": "fixture-generated-at"})
    synthetic = soup.find("meta", attrs={"name": "fixture-synthetic"})
    return {
        "title": title,
        "canonical": canonical,
        "fixture_generated_at": gen["content"] if gen else None,
        "synthetic": bool(synthetic and synthetic.get("content") == "true"),
    }


def new_record(run_id: str, row: dict, mode: str) -> dict:
    return {"run_id": run_id, "source_id": row["source_id"], "url": row["url"],
            "mode": mode, "access_route": row["access_route"],
            "permission_status": row["permission_status"],
            "retrieved_at": now_iso(), "status": None, "robots_allowed": None,
            "canonical_url": None, "title": None, "content_type": row["content_type"],
            "content_sha256": None, "bytes": 0, "synthetic": None,
            "fixture_generated_at": None, "error": None}


def handle_fixture(rec: dict, row: dict):
    path = Path(row["url"].removeprefix("fixture:"))
    if not path.exists():
        rec["error"] = f"fixture file not found: {path}"
        return
    content = path.read_bytes()
    if path.suffix == ".json":
        d = json.loads(content)
        meta = {"title": d.get("fixture_id"), "canonical": d.get("source_url"),
                "fixture_generated_at": d.get("created_at"),
                "synthetic": bool(d.get("synthetic", False))}
        rec["content_type"] = "application/json"
    else:
        meta = extract_meta(content, row["url"])
    rec.update(status=200, bytes=len(content),
               content_sha256=hashlib.sha256(content).hexdigest(),
               title=meta["title"], canonical_url=meta["canonical"],
               fixture_generated_at=meta["fixture_generated_at"],
               synthetic=meta["synthetic"])


def handle_live(rec: dict, row: dict, client: httpx.Client, robots_cache: dict):
    rec["synthetic"] = False
    rp = robots_for(client, row["url"], robots_cache)
    rec["robots_allowed"] = rp.can_fetch(UA, row["url"])
    if not rec["robots_allowed"]:
        rec["error"] = "blocked by robots.txt"
        return
    try:
        r = client.get(row["url"])
        rec["status"] = r.status_code
        rec["content_type"] = r.headers.get("content-type")
        if r.status_code == 200:
            meta = extract_meta(r.content, str(r.url))
            rec.update(bytes=len(r.content),
                       content_sha256=hashlib.sha256(r.content).hexdigest(),
                       title=meta["title"], canonical_url=meta["canonical"])
            (RAW_DIR / f"{row['source_id']}.html").write_bytes(r.content)
        else:
            rec["error"] = f"HTTP {r.status_code}"
    except httpx.HTTPError as e:
        rec["error"] = f"{type(e).__name__}: {str(e)[:150]}"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    run_id = now_iso()

    with REGISTER.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    jobs = [(r, route_of(r)) for r in rows]
    skipped = [r["source_id"] for r, m in jobs if m is None]
    jobs = [(r, m) for r, m in jobs if m]
    print(f"{len(rows)} rows | run: {len(jobs)} | skipped (not approved): {skipped}")

    robots_cache: dict = {}
    with httpx.Client(headers={"User-Agent": UA}, timeout=TIMEOUT,
                      follow_redirects=True) as client, \
         MANIFEST.open("a", encoding="utf-8") as out:
        for i, (row, mode) in enumerate(jobs):
            rec = new_record(run_id, row, mode)
            if mode == "fixture":
                handle_fixture(rec, row)
            else:
                handle_live(rec, row, client, robots_cache)
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(f"[{mode}] {rec['source_id']} status={rec['status']} "
                  f"sha={str(rec['content_sha256'])[:10]} {rec['error'] or 'ok'}")
            if mode == "live" and i < len(jobs) - 1:
                time.sleep(DELAY_S)


if __name__ == "__main__":
    main()