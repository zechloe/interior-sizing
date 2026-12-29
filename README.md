# Interior Design

An Android app for interior designers. It suggests furniture, lighting, curtain and closet sizes, works out quantities, converts units, and looks up standard sizes, AutoCAD help, spec sheet terms and drawing abbreviations. It works offline, asks for no permissions and collects nothing.

The app is one page, `app/src/main/assets/index.html`, shown by a small Android app. `tools/page.py` makes that page.

Sizes are general guidance. Confirm them with the spec sheet and local code.

`tools/checks/run.sh` tests the working page in a browser. `tools/restore-test.sh` tests the app on an emulator, with a stand-in for the phone's Gallery from `tools/gallery`.
