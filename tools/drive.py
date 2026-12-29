"""Drives the real app on the emulator through its page, with made-up data. Used by restore-test.sh."""
import json, re, subprocess, sys, time
import websocket, urllib.request

A = "app.interiorsizing"
def sh(c):
    return subprocess.run(["adb", "shell", c], capture_output=True, text=True).stdout.strip()

pid = sh("pidof " + A)
subprocess.run(["adb", "forward", "tcp:9333", "localabstract:webview_devtools_remote_" + pid], check=True)
page = json.load(urllib.request.urlopen("http://localhost:9333/json"))[0]
ws = websocket.create_connection(page["webSocketDebuggerUrl"], suppress_origin=True)
n = 0
def js(code):
    global n
    n += 1
    ws.send(json.dumps({"id": n, "method": "Runtime.evaluate", "params": {"expression": code, "awaitPromise": True, "returnByValue": True, "userGesture": True}}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == n:
            r = m["result"]
            assert "exceptionDetails" not in r, r
            return r["result"].get("value")
def shot(name):
    time.sleep(1.2)
    with open("screens/%s.png" % name, "wb") as f:
        f.write(subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout)
def front():
    return A in sh("dumpsys activity activities | grep topResumedActivity")
def go(r):
    js("go(%r)" % r); time.sleep(.5)
def box(sel):
    return js("(()=>{const r=document.querySelector(%r).getBoundingClientRect(),d=devicePixelRatio;return [(r.x+r.width/2)*d,(r.y+r.height/2)*d,window.outerHeight]})()" % sel)
top = int(re.search(r"statusBars.*?\[0,0\]\[\d+,(\d+)\]", sh("dumpsys window | grep -m1 'type=statusBars frame'")).group(1)) if "statusBars" in sh("dumpsys window | grep -m1 'type=statusBars frame'") else 128
def tap(sel):
    x, y, _ = box(sel)
    sh("input tap %d %d" % (x, y + top)); time.sleep(.8)

print("version", js("NA.version()"), "photo comes back as an image:", js("(async()=>{const i=new Image();i.src=S.nt[0].p[0].d;await i.decode();return i.naturalWidth})()"))
go("bed"); tap("#bL-f"); sh("input text 14"); tap("#bL-i"); shot("6-fraction-keys")
sh("input text 7"); tap('[data-key=" "]'); sh("input text 1"); tap('[data-key="/"]'); sh("input text 4"); time.sleep(.5)
print("typed", js("document.querySelector('#bL-i').value"), js("S.v.bL")); assert js("S.v.bL") == 175.25
sh("input keyevent BACK"); time.sleep(1); print("keyboard closed, still on", js("route()"), front()); assert js("route()") == "bed"
sh("input keyevent BACK"); time.sleep(1); print("back:", js("route()"))
# Appearance: a palette changes the page and the phone's own bars, then back to the default
go("appear"); shot("6b-appearance")
tap('[data-pal="Fig and Honey"]'); assert js("[S.bgc,S.cdc,S.mbc,S.abc].join()") == "plum,plum,butter,lilac"; shot("6c-fig")
tap('[data-pal="Plain and Quiet"]'); assert js("[S.bgc,S.cdc,S.mbc,S.abc].join()") == "black,gray,stone,cream"
# Colours: pick from a made-up image, add to the palette, change one on the wheel, type a code, save, export
go("pick"); js("S.ct='p';draw()")
js("(async()=>{const c=document.createElement('canvas');c.width=300;c.height=400;const g=c.getContext('2d');g.fillStyle='#8A9A7B';g.fillRect(0,0,300,400);g.fillStyle='#C46A4F';g.fillRect(0,200,300,200);await cpLoad(await new Promise(k=>c.toBlob(k,'image/png')))})()"); time.sleep(1)
x, y, _ = box("#cpc"); h = js("document.querySelector('#cpc').getBoundingClientRect().height*devicePixelRatio")
sh("input tap %d %d" % (x, y + top - h / 4)); time.sleep(.6); assert js("document.querySelector('#cpr').dataset.copy") == "#8A9A7B"
sh("input tap %d %d" % (x, y + top + h / 4)); time.sleep(.6); assert js("CP.rc.map(q=>q.hex).join()") == "#C46A4F,#8A9A7B"; shot("6d-picker")
tap('[data-rc="1"]'); tap("#cpadd"); assert js("S.ct") == "g" and js("S.cl[0].join()") == "#8A9A7B,1", js("JSON.stringify(S.cl)")
time.sleep(2); tap("#plm"); shot("6e-menu"); tap('[data-mi="4"]'); assert js("S.cm") == "comp"
tap("#plgen"); assert js("S.cl[0][0]") == "#8A9A7B"; shot("6f-palette")
tap('[data-pled="1"]'); tap("#plv"); shot("6g-wheel"); tap("#plx"); time.sleep(1); shot("6h-typing"); sh("input text C46A4F"); sh("input keyevent ENTER"); time.sleep(1.2)
assert js("S.cl[1].join()") == "#C46A4F,1", js("JSON.stringify(S.cl)")
js("S.pl=[];S.cp='';S.pn=0;draw()"); tap("#plsave"); time.sleep(1); tap("#plnok"); time.sleep(1); assert js("S.pl.map(p=>p.n).join()") == "Palette 1"
time.sleep(2); tap("#plout"); shot("6i-export"); tap("#plpng"); time.sleep(2); f = sh("ls -l /sdcard/Download"); print(f); assert "Palette 1.png" in f
time.sleep(1); tap("#plmine"); assert js("route()") == "pals"; shot("6j-my-palettes")
assert js("[...document.querySelectorAll('.pst i')].every(e=>e.offsetHeight>40&&e.offsetWidth>40)")  # the colours really show
# the tabs remember their page
tap('#nav [data-go="library"]'); tap('#nav [data-go="home"]'); assert js("route()") == "pals"
sh("input keyevent BACK"); time.sleep(.8); assert js("route()") == "pick"; tap('#nav [data-go="home"]'); assert js("route()") == "home"
# Edit Home: hold a card, drag it down, save
js("S.ho=[];S.hd=[];draw()"); tap("#hedit"); x, y, _ = box('[data-hc="conv"]'); y += top
sh("input motionevent DOWN %d %d" % (x, y)); time.sleep(.6)
for k in range(1, 9):
    sh("input motionevent MOVE %d %d" % (x, y + k * 60))
shot("6k-drag"); sh("input motionevent UP %d %d" % (x, y + 480)); time.sleep(1); o = js("HE.join()"); print("dragged", o); assert js("HE.indexOf('conv')") > 1
sh("input keyevent BACK"); time.sleep(.8); assert js("!!document.querySelector('#hyes')"); tap("#hyes"); assert js("homeIds().join()") == o; shot("6l-home")
sh("input swipe 540 1600 540 900 300"); time.sleep(1); assert js("document.querySelector('#view').scrollTop") > 0
js("S.ho=[];S.hd=[];draw()"); go("outlet"); shot("7-outlet"); go("conv"); shot("8-converter"); go("note-n1"); shot("9-note")
for k in ("pdf", "docx", "txt"):
    js("exportNotes(%r,'n1')" % k); time.sleep(1)
shot("9b-exported"); f = sh("ls -l /sdcard/Download"); print(f); assert f.count("Title.") == 3
js("copyT('Copied words')"); time.sleep(1)
js("exportNotes('copy','n1')"); shot("9c-copied")
js("location.replace('#home');hist=0"); time.sleep(.5)
js("S.q='';draw()")
bad = 0
for i in range(14):
    tap("#q"); sh("input text window"); time.sleep(.6); a = js("S.q"); f = front()
    sh("input keyevent BACK"); time.sleep(.6); g = front()
    js("S.q='';draw()"); print("round", i, a, f, g)
    if a != "window" or not f or not g:
        bad += 1; shot("bad-%d" % i)
print("bad rounds", bad)
sh("input keyevent BACK"); time.sleep(1.5); print("back on Home leaves the app:", not front())
sh("am start -n %s/.MainActivity" % A); time.sleep(1.5); print("and it is still there:", sh("pidof " + A) == pid, front())
sys.exit(1 if bad else 0)
