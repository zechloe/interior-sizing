"""Drives the real app on the emulator through its page, with made-up data. Used by restore-test.sh."""
import glob, json, re, subprocess, sys, time
import websocket, urllib.request

A = "app.interiorsizing"
def sh(c):
    return subprocess.run(["adb", "shell", c], capture_output=True, text=True).stdout.strip()

def connect():
    global pid, ws
    pid = sh("pidof " + A)
    subprocess.run(["adb", "forward", "tcp:9333", "localabstract:webview_devtools_remote_" + pid], check=True)
    page = json.load(urllib.request.urlopen("http://localhost:9333/json"))[0]
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], suppress_origin=True)
connect()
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

def again():  # the phone closes the app completely, then it is opened again
    sh("am force-stop " + A); time.sleep(1); sh("am start -W -n %s/.MainActivity" % A); time.sleep(6); connect()
def code():
    return js("document.querySelector('#cpr').dataset.copy")
def fits():  # Home's last row ends above the tabs
    return js("Math.max(...[...document.querySelectorAll('.hg .ht')].map(e=>e.getBoundingClientRect().bottom))<=document.querySelector('#nav').getBoundingClientRect().top")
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
# Colours. Without Gallery, the phone's own photo app opens instead, and coming back without a photo changes nothing
go("pick"); js("plBlank();S.ct='p';draw()"); tap(".cpe"); time.sleep(2); print("photo app without Gallery:", sh("dumpsys activity activities | grep topResumedActivity"))
for _ in range(4):
    if front(): break
    sh("input keyevent BACK"); time.sleep(1.5)
assert front() and js("route()") == "pick" and js("!CP.cv")
# with Gallery: one photo for Colours, straight from Gallery
subprocess.run(["adb", "install", glob.glob("tools/gallery/build/outputs/apk/debug/*.apk")[0]], check=True)
tap(".cpe"); time.sleep(3); assert front() and code() == "#C46A4F", code(); shot("6d-from-gallery")
log = subprocess.run(["adb", "logcat", "-d", "-s", "TestGallery"], capture_output=True, text=True).stdout; print(log); assert "action.PICK several=false" in log
# pick from a made-up image, add to the palette, change one on the wheel, type a code
js("(async()=>{const c=document.createElement('canvas');c.width=300;c.height=400;const g=c.getContext('2d');g.fillStyle='#8A9A7B';g.fillRect(0,0,300,400);g.fillStyle='#C46A4F';g.fillRect(0,200,300,200);await cpLoad(await new Promise(k=>c.toBlob(k,'image/png')))})()"); time.sleep(1)
x, y, _ = box("#cpc"); h = js("document.querySelector('#cpc').getBoundingClientRect().height*devicePixelRatio")
sh("input tap %d %d" % (x, y + top - h / 4)); time.sleep(.6); assert code() == "#8A9A7B"
sh("input tap %d %d" % (x, y + top + h / 4)); time.sleep(.6); assert js("CP.rc.map(q=>q.hex).join()") == "#C46A4F,#8A9A7B"; shot("6d-picker")
tap('[data-rc="1"]'); tap("#cpadd"); assert js("S.ct") == "g" and js("S.cl[0].join()") == "#8A9A7B,1", js("JSON.stringify(S.cl)")
time.sleep(2); tap("#plm"); shot("6e-menu"); tap('[data-mi="4"]'); assert js("S.cm") == "comp"
tap("#plnum"); shot("6e-number"); tap('[data-mi="1"]'); assert js("S.cl.length") == 4
tap("#plgen"); assert js("S.cl[0][0]") == "#8A9A7B"; shot("6f-palette")
tap('[data-pled="1"]'); tap("#plv"); shot("6g-wheel"); tap("#plx"); time.sleep(1); shot("6h-typing"); sh("input text C46A4F"); sh("input keyevent ENTER"); time.sleep(1.2)
assert js("S.cl[1].join()") == "#C46A4F,1", js("JSON.stringify(S.cl)")
js("S.pl=[];S.cp='';S.pn=0;draw()"); tap("#plout"); shot("6i-export"); tap("#plpng"); time.sleep(2); f = sh("ls -l /sdcard/Download"); print(f); assert "Palette 1.png" in f
time.sleep(1)
# the app is closed partway: the same palette, image and spot are there after opening it again
was = js("JSON.stringify([S.cl,S.cn,CP.x,CP.y,CP.rc])"); again(); assert js("route()") == "pick" and js("JSON.stringify([S.cl,S.cn,CP.x,CP.y,CP.rc])") == was; shot("6j-reopened")
js("S.ct='p';draw()"); time.sleep(.5); assert code() == "#8A9A7B", code(); js("S.ct='g';draw()")
# saving starts a new palette, so the next save makes a second one
tap("#plsave"); time.sleep(1); tap("#plnok"); time.sleep(2.5); assert js("S.cl.length") == 0 and js("S.pl.map(p=>p.n).join()") == "Palette 1"; shot("6k-after-saving")
tap("#plgen"); tap("#plsave"); time.sleep(1); tap("#plnok"); time.sleep(2.5); assert js("S.pl.map(p=>p.n).join()") == "Palette 1,Palette 2" and js("S.pl[0].c[1][0]") == "#C46A4F"
# remove one colour, after a question
tap("#plgen"); tap('[data-plrm="0"]'); shot("6l-remove"); tap("#ayes"); assert js("S.cl.length") == 3
# leaving with unsaved work asks first
tap('#nav [data-go="library"]'); assert js("route()") == "pick"; shot("6m-leave"); tap("#ano"); assert js("route()") == "library" and js("S.cl.length") == 0
sh("input swipe 540 1600 540 900 300"); time.sleep(1); assert js("document.querySelector('#view').scrollTop") > 0
tap('#nav [data-go="home"]')
if js("route()") != "pick": go("pick")
js("S.ct='g';draw()"); tap("#plmine"); assert js("route()") == "pals"; tap("[data-plmenu]"); shot("6n-options"); tap('[data-mi="2"]'); time.sleep(.5); assert js("S.pl.at(-1).n") == "Palette 2 Copy (1)", js("S.pl.at(-1).n"); time.sleep(2); shot("6o-my-palettes")
assert js("[...document.querySelectorAll('.pst i')].every(e=>e.offsetHeight>40&&e.offsetWidth>40)")  # the colours really show
# the tabs remember their page
tap('#nav [data-go="library"]'); tap('#nav [data-go="home"]'); assert js("route()") == "pals"
sh("input keyevent BACK"); time.sleep(.8); assert js("route()") == "pick"
# close the image: it is gone from the phone's storage too
js("S.ct='p';draw()"); time.sleep(.5); tap("#cpx"); shot("6p-close-image"); tap("#ayes"); assert js("!CP.cv") and js("NA.loadImage()") == ""
tap('#nav [data-go="home"]'); assert js("route()") == "home"
# Home fits right after opening
js("S.ho=[];S.hd=[];draw()"); time.sleep(1); again(); assert js("route()") == "home" and fits(); assert js("document.querySelector('#top h1').textContent") == "Interior Design"; shot("6q-home-opened")
# Edit Home: hold a card, drag it down, save
js("S.ho=[];S.hd=[];draw()"); tap("#hedit"); x, y, _ = box('[data-hc="conv"]'); y += top
sh("input motionevent DOWN %d %d" % (x, y)); time.sleep(.6)
for k in range(1, 9):
    sh("input motionevent MOVE %d %d" % (x, y + k * 60))
shot("6r-drag"); sh("input motionevent UP %d %d" % (x, y + 480)); time.sleep(1); o = js("HE.join()"); print("dragged", o); assert js("HE.indexOf('conv')") > 1
sh("input keyevent BACK"); time.sleep(.8); assert js("!!document.querySelector('#hyes')"); tap("#hyes"); assert js("homeIds().join()") == o; shot("6s-home"); assert fits()
go("help"); sh("input swipe 540 1600 540 900 300"); time.sleep(1); assert js("document.querySelector('#view').scrollTop") > 0  # still scrolls after a drag
js("document.querySelector('#view').scrollTop=0"); tap("#hq"); sh("input text palette"); time.sleep(1); shot("6t-help-search"); assert js("document.querySelectorAll('#hl details,#hl .card').length") > 0
sh("input keyevent BACK"); time.sleep(1); js("hq=''")
js("S.ho=[];S.hd=[];draw()"); go("outlet"); shot("7-outlet"); go("conv"); shot("8-converter"); go("note-n1"); shot("9-note")
# several photos at once in Notes
had = js("S.nt[0].p.length"); js("document.querySelector('#addph').scrollIntoView({block:'center'})"); time.sleep(.5); tap("#addph"); time.sleep(4); print("photos", had, js("S.nt[0].p.length")); assert front() and js("S.nt[0].p.length") == had + 3; shot("9a-photos")
log = subprocess.run(["adb", "logcat", "-d", "-s", "TestGallery"], capture_output=True, text=True).stdout; assert "action.GET_CONTENT several=true" in log, log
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
