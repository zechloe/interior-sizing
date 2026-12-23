"""Makes the app's page from the working page.

Usage: python3 tools/page.py working-page.html
Leaves out everything marked <sample>, and switches on everything marked <app>. The app uses the phone's own font.
"""
import pathlib, re, sys

here = pathlib.Path(__file__).parent
s = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
s = re.sub(r"/\*<sample>\*/.*?/\*</sample>\*/", "", s, flags=re.S)
s = re.sub(r"/\*<app>(.*?)</app>\*/", r"\1", s, flags=re.S)
s, n = re.subn(r'<meta name="[a-z]*:search"[^>]*>\n?', "", s); assert n == 1
s = s.replace('<div id="splash"></div>', "")  # the app draws its own splash

for bad in ("For Testing", "Sample ", "sample is", "<sample>", "<app>", "googleapis"):
    assert bad not in s, bad
(here.parent / "app/src/main/assets/index.html").write_text(s, encoding="utf-8")
print("page:", len(s), "characters")
