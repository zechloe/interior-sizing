#!/bin/bash
# Runs on an emulator. Made-up data only.
set -euxo pipefail
A=app.interiorsizing
APK=app/build/outputs/apk/debug/app-debug.apk
mkdir -p screens
which ffmpeg || sudo apt-get install -y -q ffmpeg >/dev/null 2>&1
# small copies of the screenshots go in the log, so they can be looked at from there
show() { set +x; adb logcat -d -b crash | tail -40; pip install -q pillow >/dev/null 2>&1 || true; python3 tools/show.py || true; }
trap show EXIT
# updating from each earlier release keeps everything
printf '/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAMCAgICAgMCAgIDAwMDBAYEBAQEBAgGBgUGCQgKCgkICQkKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8QEBD/yQALCAABAAEBAREA/8wABgAQEAX/2gAIAQEAAD8A0s8g/9k=' | base64 -d > photo.jpg
pip install -q websocket-client
NEW=$(sed -n 's/.*versionName "\(.*\)"/\1/p' app/build.gradle)
python3 tools/upgrade-test.py old-1.0.0.apk "$APK" 1.0.0 "$NEW"
python3 tools/upgrade-test.py old-1.1.0.apk "$APK" 1.1.0 "$NEW"
python3 tools/upgrade-test.py old-1.1.1.apk "$APK" 1.1.1 "$NEW"
python3 tools/upgrade-test.py old-1.2.0.apk "$APK" 1.2.0 "$NEW"
python3 tools/upgrade-test.py old-1.3.0.apk "$APK" 1.3.0 "$NEW"
snap() { sleep "${2:-6}"; adb exec-out screencap -p > "screens/$1.png"; }
file() { adb exec-out run-as $A cat "files/data/$1"; }
adb install "$APK"
adb shell am start -W -n $A/.MainActivity
# the first open, over and over: the splash, then Home with nothing missing
for r in 1 2 3; do
  adb shell am force-stop $A; adb shell pm clear $A; adb logcat -c
  adb shell screenrecord --time-limit 11 --size 540x1200 /sdcard/open$r.mp4 & sleep 1.5
  adb shell am start -W -n $A/.MainActivity | grep TotalTime
  wait; adb pull /sdcard/open$r.mp4 open$r.mp4
  ffmpeg -loglevel error -i open$r.mp4 -vf "fps=3,scale=130:-1,tile=20x2" -frames:v 1 -y screens/1-open$r.png
  adb logcat -d | grep -iE "T fonts|T off|T frame|tile memory|cr_|interiorsiz.*skipped" | tail -8 || true
done
adb shell dumpsys package com.android.webview com.google.android.webview | grep -m2 versionName || true
adb shell am force-stop $A
# made-up saved data, with one photo
cat > state.json <<'J'
{"ver":6,"unit":"ft","also":"in","fav":["sofa","item-dry"],"fn":{"sofa":"Room Name"},"nt":[{"id":"n1","t":"Title","g":"Client Name","b":"Note text","u":1766000000000,"p":[{"k":"photoone","w":1,"h":1,"z":160}]}],"sites":[{"id":"s1","t":"Client Name","u":1766000000000,"c":{"0.1":1},"x":["My item"]}],"ow":[{"id":"o1","k":"a","a":"XYZ","m":"Meaning","d":"","t":"G"}],"own":[{"id":"own1","own":1,"n":"My Entry","g":"Seating","w":30,"d":30,"h":30}],"r":{"wk":32},"bgc":"plum","cdc":"berry","mbc":"butter","abc":"lilac","ho":["conv","sizeit"],"hd":["abbr"],"cl":[["#8A9A7B",1],["#C46A4F",0]],"cp":"","pd":1,"cn":3,"cd":4,"pn":1,"pl":[{"id":"p1","n":"Palette 1","c":[["#8A9A7B",1],["#C46A4F",0]],"u":1766000000000}],"fl":{"b":{},"m":{"c":108,"d":80},"s":{}}}
J
adb push state.json /data/local/tmp/state.json; adb push photo.jpg /data/local/tmp/photo.jpg
adb shell "run-as $A mkdir -p files/data/photos"
adb shell "cat /data/local/tmp/state.json | run-as $A sh -c 'cat > files/data/state.json'"
adb shell "cat /data/local/tmp/photo.jpg | run-as $A sh -c 'cat > files/data/photos/photoone.jpg'"
adb shell am start -W -n $A/.MainActivity
snap 2-with-data 10
adb shell input keyevent HOME; sleep 3
file state.json > before.json; file photos/photoone.jpg > before.jpg
cmp photo.jpg before.jpg
# back up, remove, install again
adb shell bmgr enable true
adb shell bmgr transport com.android.localtransport/.LocalTransport
adb shell settings put secure backup_local_transport_parameters 'is_encrypted=true'
adb shell bmgr backupnow $A | tee backup.txt
grep -q "Package $A with result: Success" backup.txt
adb uninstall $A
adb install "$APK"
sleep 8
file state.json > after.json; file photos/photoone.jpg > after.jpg
cmp before.json after.json
cmp before.jpg after.jpg
adb shell am start -W -n $A/.MainActivity
snap 3-restored 10
file state.json > opened.json
python3 - <<'P'
import json
a, b = json.load(open('before.json')), json.load(open('opened.json'))
for k in ('fav', 'fn', 'nt', 'sites', 'ow', 'own', 'r', 'bgc', 'cdc', 'mbc', 'abc', 'ho', 'hd', 'cl', 'cp', 'pd', 'cn', 'cd', 'pn', 'pl', 'fl', 'unit', 'also'):
    assert a[k] == b[k], k
assert b['nt'][0]['g'] == 'Client Name' and b['fl']['m']['c'] == 108
print('Everything came back')
P
# type in a box, to see the keyboard and that typing is saved
adb logcat -c
adb shell input tap 540 360; snap 4-tap 3
adb shell input text window; snap 5-typed 2
adb shell dumpsys activity activities | grep -E "ResumedActivity|topResumed" || true
adb logcat -d | grep -iE "interiorsizing|am_|crash|died|chromium|WindowManager: .*finish|ANR" | grep -v "SHOT" | tail -60
file state.json | grep -q '"q":"window"'
adb shell pidof $A
adb logcat -c
python3 tools/drive.py || { adb logcat -d | grep -iE "interiorsizing|ActivityManager|ActivityTaskManager|crash|died" | tail -80; exit 1; }
# drive.py closes the app completely on purpose, which the phone also logs as "app died, no saved state"
adb logcat -d | grep -E "FATAL|died" | grep -v "app died, no saved state" | grep interiorsizing && exit 1 || true
# back within the hour: no splash. Back after two hours: the splash, then the same screen
adb shell input keyevent HOME; sleep 2; adb shell am start -n $A/.MainActivity; snap 10-back-soon 0.4
adb shell input keyevent HOME; sleep 2; adb root; sleep 4
adb shell "date @\$(( \$(date +%s) + 7200 ))"
adb shell am start -n $A/.MainActivity; snap 11-back-late 0.4; snap 12-after 3
