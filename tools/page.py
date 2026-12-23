"""Makes the app's page from the working page.

Usage: python3 tools/page.py working-page.html
Leaves out everything marked <sample>, switches on everything marked <app>, and puts the fonts inside the page.
"""
import base64, pathlib, re, sys

here = pathlib.Path(__file__).parent
s = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
s = re.sub(r"/\*<sample>\*/.*?/\*</sample>\*/", "", s, flags=re.S)
s = re.sub(r"/\*<app>(.*?)</app>\*/", r"\1", s, flags=re.S)
s, n = re.subn(r'<meta name="[a-z]*:search"[^>]*>\n?', "", s); assert n == 1
s = s.replace('<div id="splash"></div>', '<div id="splash" class="off"></div>')

def face(name, weight, file):
    b = base64.b64encode((here / "fonts" / file).read_bytes()).decode()
    return "@font-face{font-family:'%s';font-weight:%s;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}" % (name, weight, b)

css = (face("DM Serif Display", 400, "dm-serif-display-latin-400-normal.woff2")
       + face("Nanum Myeongjo", 400, "nanum-myeongjo-latin-400-normal.woff2")
       + face("Nanum Myeongjo", 700, "nanum-myeongjo-latin-700-normal.woff2"))
s, n = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', lambda m: "<style>" + css + "</style>", s); assert n == 1
for bad in ("For Testing", "Sample ", "sample is", "<sample>", "<app>", "googleapis"):
    assert bad not in s, bad
(here.parent / "app/src/main/assets/index.html").write_text(s, encoding="utf-8")
print("page:", len(s), "characters")
