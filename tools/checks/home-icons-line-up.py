import os
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for font,H in [('Roboto',649),('Inter',649),('Inter',560),('Roboto',740)]:
        cx=b.new_context(viewport={'width':360,'height':H},device_scale_factor=3,has_touch=True,is_mobile=True); pg=cx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route('http*://**',lambda r:r.abort()); pg.goto('file://'+os.getcwd()+'/index.html'); pg.wait_for_timeout(1900); pg.add_style_tag(content=f"*{{font-family:'{font}'!important}}")
        for o in 'a':
            pg.evaluate(f"()=>{{draw()}}"); pg.wait_for_timeout(200)
            m=pg.evaluate("""()=>{const r=x=>Math.round(x*10)/10,T=[...document.querySelectorAll('.ht')].map(e=>{const c=e.getBoundingClientRect(),i=e.querySelector('svg').getBoundingClientRect(),t=e.querySelector('span').getBoundingClientRect(),g=document.createRange();g.selectNodeContents(e.querySelector('span'));const q=g.getBoundingClientRect();return {off:r(i.left+i.width/2-c.left-c.width/2),h:r(i.height),w:r(i.width),mid:r(i.top+i.height/2-c.top),above:r(i.top-c.top),below:r(c.bottom-q.bottom),over:q.left<c.left+2||q.right>c.right-2||q.height>35}}),v=document.querySelector('#view');return {maxOff:Math.max(...T.map(t=>Math.abs(t.off))),heights:[...new Set(T.map(t=>t.h))],mids:[...new Set(T.map(t=>t.mid))],widths:T.map(t=>t.w),above:T[0].above,below:[...new Set(T.map(t=>t.below))],over:T.filter(t=>t.over).length,scroll:v.scrollHeight-v.clientHeight}}"""); print(font,H,o,m); pg.screenshot(path=f'shots/26{font}{H}{o}.png')
        pg.evaluate("()=>{S.hd=['qty'];save()}"); pg.reload(); pg.wait_for_timeout(1700); assert pg.locator('.ht').count()==9
        if H==649: pg.evaluate("()=>{go('home');}"); pg.tap('#hedit'); pg.wait_for_timeout(300); pg.screenshot(path=f'shots/26{font}-edit.png')
        cx.close()
print(errs or 'no errors')
