"""Tarkista julkiset lähdekohdat muuttamatta vertailuarvoja."""
import argparse
import hashlib
import io
import json
import logging
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from bs4 import BeautifulSoup
from pypdf import PdfReader


logging.getLogger('pypdf').setLevel(logging.ERROR)


def sources():
    return json.loads(Path(__file__).with_name("lahteet.json").read_text("utf-8"))


def normal(text):
    return " ".join(unicodedata.normalize("NFC", text).replace("\xad", "").split())


def finlex(html, section):
    # Finlex toimittaa säädöstekstin JSON-merkkijonoina. Älä suorita sivun koodia.
    chunks = re.findall(r'<script[^>]*>self\.__next_f\.push\((\[1,.*?\])\)</script>',
                        html, re.S)
    data = "".join(json.loads(chunk)[1] for chunk in chunks)
    if f'"headingId":"{section}"' not in data:
        return []
    parts = re.findall(r'"className":"highlightable","children":("(?:[^"\\]|\\.)*")', data)
    return [normal(json.loads(part)) for part in parts]


def excerpt(item, raw):
    url, fragment = urldefrag(item["url"])
    if fragment.startswith("page="):
        page = PdfReader(io.BytesIO(raw)).pages[int(fragment[5:]) - 1]
        return normal(page.extract_text())
    html = raw.decode("utf-8")
    if urlsplit(url).hostname == "www.finlex.fi":
        lines = finlex(html, fragment)
    else:
        doc = BeautifulSoup(html, "html.parser")
        main = doc.find("main") or doc
        if "lomake" in item and not main.find("a", href=item["lomake"]):
            return ""
        lines = [normal(node.get_text(" ", strip=True))
                 for node in main.find_all(["p", "li"]) if not node.find(["li", "p"])]
    pattern = re.compile(item["poimi"], re.I)
    return "\n".join(line for line in lines if pattern.search(line))


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(url):
    address = urldefrag(url).url
    request = Request(address, headers={
        "User-Agent": "Ohjehavainnot/1 (+https://github.com/rakoivun/ohjehavainnot)"
    })
    client = build_opener(NoRedirect)
    for attempt in range(2):
        try:
            with client.open(request, timeout=16) as response:
                if response.status != 200:
                    raise ValueError("Odottamaton HTTP-vastaus")
                return response.read()
        except HTTPError as exc:
            if exc.code < 500 or attempt:
                raise
        except (URLError, TimeoutError):
            if attempt:
                raise
        time.sleep(3)


def check(item, download=fetch):
    try:
        text = excerpt(item, download(item["url"]))
    except Exception as exc:
        # Raporttiin ei tulosteta latauksen sisältöä, henkilötietoja tai polkuja.
        return "Lukuvirhe (" + type(exc).__name__ + ")", ""
    if not text:
        return "Kohtaa tai linkkiä ei löytynyt", ""
    actual = digest(text)
    return ("Ennallaan" if actual == item["sha256"] else "Muuttunut"), actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tiivisteet", action="store_true", help="Näytä luettujen kohtien SHA-256.")
    args = parser.parse_args()
    print("## Lähdevertailu", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    print("\n| Havainto | Lähde | Vertailu |\n|---|---|---|")
    items, problems = sources(), []
    for item in items:
        status, sha = check(item)
        if status != "Ennallaan":
            problems.append(item["havainto"])
        suffix = f" \x60{sha}\x60" if args.tiivisteet and sha else ""
        print(f'| {item["havainto"]} | [{item["nimi"]}]({item["url"]}) | {status}{suffix} |', flush=True)
        time.sleep(0.6)
    print(f"\n{len(items) - len(problems)}/{len(items)} lähdettä ennallaan.")
    if problems:
        print("Tarkista havainnot", ", ".join(map(str, sorted(set(problems)))))
    print("Tulos koskee vain valittuja lähdekohtia. Muutoksen merkitys arvioidaan erikseen.")
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
