import os
# past bug, December 29, 2026: at first open Home was measured before the tabs were drawn and its last row was cut off
import http.server,threading
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8130),Q); threading.Thread(target=s.serve_forever,daemon=True).start()
J="()=>{const v=document.querySelector('#view'),n=document.querySelector('#nav').getBoundingClientRect().top,t=Math.max(...[...document.querySelectorAll('.hg .ht')].map(x=>x.getBoundingClientRect().bottom));return [v.scrollHeight-v.clientHeight,Math.round(n-t)]}"
bad=0;e=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in ((360,560),(360,649),(360,740),(412,800)):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2); pg=c.new_page(); pg.on('pageerror',lambda x:e.append(str(x)))
        pg.goto('http://127.0.0.1:8130/index.html'); pg.wait_for_timeout(3500); r=pg.evaluate(J); print(w,h,'first open',r); bad+=r[0]>0
        if h==649: pg.screenshot(path='shots/28-home.png')
        pg.reload(); pg.wait_for_timeout(3000); r=pg.evaluate(J); bad+=r[0]>0
        pg.set_viewport_size({'width':w,'height':h-60}); pg.wait_for_timeout(300); r=pg.evaluate(J); print('  shorter',r)
        pg.set_viewport_size({'width':w,'height':h}); pg.wait_for_timeout(300)
        pg.evaluate("go('settings')"); pg.wait_for_timeout(400); pg.click('[data-go="vers"]'); pg.wait_for_timeout(600)
        if h==649: pg.screenshot(path='shots/28-versions.png')
        pg.evaluate("go('home')"); pg.wait_for_timeout(400); r=pg.evaluate(J); print('  back home',r); bad+=r[0]>0; c.close()
    b.close()
print('bad',bad,e or 'no errors')
