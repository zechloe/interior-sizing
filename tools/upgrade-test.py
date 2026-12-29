"""Updates the app over an earlier release on the emulator and checks that everything saved is still there.

Used by restore-test.sh. Made-up data only. Usage: python3 tools/upgrade-test.py old.apk new.apk old-version new-version
"""
import json, subprocess, sys, time, urllib.request
import websocket

A = "app.interiorsizing"
old_apk, new_apk, old_v, new_v = sys.argv[1:5]
first = old_v == "1.0.0"

def adb(*a, **k):
    return subprocess.run(["adb", *a], capture_output=True, check=True, **k).stdout

def sh(c):
    return adb("shell", c).decode().strip()

def open_app():
    sh("am start -W -n %s/.MainActivity" % A)
    time.sleep(8)
    adb("forward", "tcp:9334", "localabstract:webview_devtools_remote_" + sh("pidof " + A))
    page = json.load(urllib.request.urlopen("http://localhost:9334/json"))[0]
    return websocket.create_connection(page["webSocketDebuggerUrl"], suppress_origin=True)

def js(ws, code):
    ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": code, "awaitPromise": True, "returnByValue": True}}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == 1:
            r = m["result"]
            assert "exceptionDetails" not in r, r
            return r["result"].get("value")

def read(name):
    return adb("exec-out", "run-as", A, "cat", "files/data/" + name)

def put(local, name):
    adb("push", local, "/data/local/tmp/put")
    sh("cat /data/local/tmp/put | run-as %s sh -c 'cat > files/data/%s'" % (A, name))

six = old_v in ("1.2.0", "1.3.0")  # already has the colour choices of today
state = {"ver": 4 if first else 6 if six else 5, "unit": "ft", "also": "in", "fav": ["sofa", "item-dry", "item-mpe"], "fn": {"sofa": "Room Name"},
         "nt": [{"id": "n1", "t": "Title", "g": "Client Name", "b": "Note text", "u": 1766000000000, "p": [{"k": "photoone", "w": 1, "h": 1, "z": 160}]}],
         "sites": [{"id": "s1", "t": "Client Name", "u": 1766000000000, "c": {"0.1": 1}, "x": ["My item"]}],
         "ow": [{"id": "o1", "k": "a", "a": "XYZ", "m": "Meaning", "d": "", "t": "G"}],
         "own": [{"id": "own1", "own": 1, "n": "My Entry", "g": "Seating", "w": 30, "d": 30, "h": 30}],
         "r": {"wk": 32}, "my": {"mpes2": 28, "clcs7": 11, "mvas0": 64}, "notes": {"mpe": "My note"}, "v": {"kW": 96, "kH": 96}, "o": {"kt": "s"},
         **({"bgc": "plum", "cdc": "berry", "mbc": "butter", "abc": "lilac"} if six else {"bgc": "S", "cdc": "C"}), "fl": {"b": {}, "m": {"c": 108, "d": 80}, "s": {}}}
pals = old_v == "1.3.0"  # already has palettes
if pals: state.update(ho=["conv", "sizeit"], hd=["abbr"], pn=1, pl=[{"id": "p1", "n": "Palette 1", "c": [["#8A9A7B", 1]], "u": 1766000000000}], cp="", cl=[["#8A9A7B", 1], ["#C46A4F", 0]])
open("old-state.json", "w").write(json.dumps(state))
photo = open("photo.jpg", "rb").read()

adb("install", old_apk)
open_app()
sh("am force-stop " + A)
sh("run-as %s mkdir -p files/data/photos" % A)
put("old-state.json", "state.json")
put("photo.jpg", "photos/photoone.jpg")
ws = open_app()
assert js(ws, "NA.version()").startswith("Version %s " % old_v)
js(ws, "save()")  # the old app writes the file in its own words
time.sleep(2)
before = json.loads(read("state.json"))
sh("am force-stop " + A)

adb("install", "-r", new_apk)  # the update, over the top
ws = open_app()
assert js(ws, "NA.version()").startswith("Version %s " % new_v)
assert js(ws, "(async()=>{const i=new Image();i.src=S.nt[0].p[0].d;await i.decode();return i.naturalWidth})()") > 0
js(ws, "save()")
time.sleep(2)
after = json.loads(read("state.json"))
lost = [k for k in before if k not in ("ver", "bgc", "cdc") and before[k] != after.get(k)]
assert not lost, lost
# the S and C colours are no longer choices, so they switch to the default
assert [after[k] for k in ("ver", "bgc", "cdc", "mbc", "abc")] == [6, *(["plum", "berry", "butter", "lilac"] if six else ["black", "gray", "stone", "cream"])], after
assert js(ws, "S.px.l") == "col" and after["pd"] == (1 if pals else 0) and after["cn"] == (2 if pals else 5)  # an unsaved palette is still there
assert pals or after["pl"] == []  # the new parts start empty
assert read("photos/photoone.jpg") == photo
for k, v in state.items():
    if k not in ("ver", "bgc", "cdc", "v", "o", "fl"):
        assert after[k] == v, k
print("Updated from %s: everything saved is still there" % old_v)
with open("screens/0-updated-%s.png" % old_v, "wb") as f:
    f.write(adb("exec-out", "screencap", "-p"))
sh("am force-stop " + A)
adb("uninstall", A)
