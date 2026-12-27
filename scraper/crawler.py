import json
import time
from collections import deque
from urllib.robotparser import RobotFileParser

import requests

from . import scraper_config as cfg
from .html_scraper import extract_html
from .link_discovery import discover_links, is_allowed
from .pdf_scraper import extract_pdf


def load_robots(session: requests.Session) -> RobotFileParser:
    robots = RobotFileParser()
    r = session.get(f"{cfg.BASE_URL}/robots.txt", timeout=cfg.TIMEOUT)
    if r.status_code == 404:
        robots.parse([])
    else:
        r.raise_for_status()
        robots.parse(r.text.splitlines())
    return robots


def crawl() -> None:
    cfg.RAW_DIR.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = cfg.USER_AGENT
    robots = load_robots(session)

    queue = deque(cfg.START_URLS)
    seen = set(cfg.START_URLS)
    saved_urls = set()
    visited = 0

    with open(cfg.OUTPUT_FILE, "w", encoding="utf-8") as out, \
         open(cfg.FAILED_FILE, "w", encoding="utf-8") as failed:
        while queue and visited < cfg.MAX_URLS:
            url = queue.popleft()
            if not robots.can_fetch(cfg.USER_AGENT, url):
                continue
            visited += 1
            time.sleep(cfg.DELAY_SECONDS)
            try:
                r = session.get(url, timeout=cfg.TIMEOUT)
                r.raise_for_status()
                final_url = r.url
                if not is_allowed(final_url) or final_url in saved_urls:
                    continue
                content_type = r.headers.get("content-type", "").lower()

                if "application/pdf" in content_type:
                    kind = "pdf"
                    title, text = extract_pdf(r.content, final_url)
                elif "text/html" in content_type:
                    kind = "html"
                    title, text = extract_html(r.text)
                    for link in discover_links(r.text, final_url):
                        if link not in seen:
                            seen.add(link)
                            queue.append(link)
                else:
                    continue

                if len(text.split()) < cfg.MIN_WORDS:
                    failed.write(f"NO_TEXT\t{final_url}\n")
                    continue

                record = {"url": final_url, "title": title, "type": kind, "text": text}
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                out.flush()
                saved_urls.add(final_url)
                print(f"[{len(saved_urls)} saved | {len(queue)} queued] {final_url}")
            except Exception as error:
                failed.write(f"ERROR\t{url}\t{error}\n")
                print(f"Failed: {url} ({error})")

    print(f"Done: {len(saved_urls)} documents in {cfg.OUTPUT_FILE}")


if __name__ == "__main__":
    crawl()
