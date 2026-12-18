"""Download the Home Office small boats time series into archive/.
    python3 scripts/fetch.py        (standard library only)

The spreadsheet's URL changes every week, so it is resolved from the GOV.UK Content API entry for
the publication page: the attachment titled "Migrants detected crossing the English Channel in
small boats – time series". Writes archive/time-series.ods (as downloaded),
archive/publication-page.html (the page, whose footer states the Open Government Licence v3.0)
and archive/sources.json (URL, bytes, sha256, date).
Requests carry an identified User-Agent with a project contact; no personal details.
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
PAGE = "https://www.gov.uk/government/publications/migrants-detected-crossing-the-english-channel-in-small-boats"
API = "https://www.gov.uk/api/content/government/publications/migrants-detected-crossing-the-english-channel-in-small-boats"


def get(url):
    for attempt in range(1, 6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry any network error, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


content = json.loads(get(API))
series = [a for a in content["details"]["attachments"] if "time series" in a.get("title", "").lower() and a.get("url", "").endswith(".ods")]
if len(series) != 1:
    raise SystemExit(f"fetch: expected one .ods time-series attachment, found {[a.get('title') for a in series]}")
url = series[0]["url"]
files = []
for name, src in [("time-series.ods", url), ("publication-page.html", PAGE)]:
    body = get(src)
    if name.endswith(".ods") and not body.startswith(b"PK"):
        raise SystemExit(f"fetch: {src} is not an ODS file")
    (ARCHIVE / name).write_bytes(body)
    files.append({"name": name, "url": src, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    time.sleep(2)
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "publicUpdatedAt": content.get("public_updated_at"),
        "attachmentTitle": series[0]["title"], "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
print(f"{series[0]['title']}: {url}")
