"""Opens every source link in the app and lists the ones that don't answer. Many shops refuse robots (403, 429), which is fine."""
import concurrent.futures, pathlib, re, urllib.error, urllib.request

page = pathlib.Path("app/src/main/assets/index.html").read_text(encoding="utf-8")
links = sorted(set(re.findall(r"""['"](https://[^'"\s$]+)['"]""", page)))

def look(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Linux; Android 16) AppleWebKit/537.36 Chrome/143.0 Mobile Safari/537.36", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(r, timeout=25) as a:
            return a.status, u, a.url
    except urllib.error.HTTPError as e:
        return e.code, u, ""
    except Exception as e:
        return type(e).__name__, u, ""

with concurrent.futures.ThreadPoolExecutor(12) as pool:
    for code, u, end in sorted(pool.map(look, links), key=str):
        print(code, u, "-> " + end if end and end != u else "")
print(len(links), "links")
