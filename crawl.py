import json, time, requests, trafilatura, pymupdf
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urldefrag, urlparse
from urllib.robotparser import RobotFileParser


BASE = "https://industry.maharashtra.gov.in"
rp = RobotFileParser(BASE + "/robots.txt"); rp.read()


queue = [BASE + "/en/site-map", BASE + "/en"]
seen = set(queue)
s = requests.Session()
s.headers["User-Agent"] = "StudentRAGProject/1.0"


with open("kb.jsonl", "w", encoding="utf-8") as out:
    i = 0
    while i < len(queue) and i < 1500:
        url = queue[i]; i += 1
        if not rp.can_fetch("StudentRAGProject", url):
            continue
        try:
            r = s.get(url, timeout=30); r.raise_for_status()
            ctype = r.headers.get("content-type", "")
            if "pdf" in ctype:
                doc = pymupdf.open(stream=r.content, filetype="pdf")
                text = "\n".join(p.get_text() for p in doc)
                title = url.split("/")[-1]
            elif "html" in ctype:
                soup = BeautifulSoup(r.text, "html.parser")
                title = soup.title.get_text(strip=True) if soup.title else url
                text = trafilatura.extract(r.text, include_tables=True)
                for a in soup.find_all("a", href=True):
                    link = urldefrag(urljoin(url, a["href"]))[0]
                    p = urlparse(link)
                    ok = p.netloc == urlparse(BASE).netloc and (
                        p.path.startswith("/en") or p.path.lower().endswith(".pdf"))
                    if ok and link not in seen:
                        seen.add(link); queue.append(link)
            else:
                continue
            if text and len(text.split()) > 30:
                out.write(json.dumps({"url": url, "title": title, "text": text},
                                     ensure_ascii=False) + "\n")
            else:
                print("No text:", url)
        except Exception as e:
            print("Failed:", url, e)
        time.sleep(1)   # be gentle with a government server