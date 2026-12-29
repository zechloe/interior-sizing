import os
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for font,H in [('Roboto',649),('Inter',649),('Roboto',720),('Inter',560)]:
        cx=b.new_context(viewport={'width':360,'height':H},device_scale_factor=2,has_touch=True,is_mobile=True); pg=cx.new_page(); c=cx.new_cdp_session(pg)
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.route('http*://**',lambda r:r.abort()); pg.goto('file://'+os.getcwd()+'/index.html'); pg.wait_for_timeout(1900); pg.add_style_tag(content=f"*{{font-family:'{font}'!important}}")
        J=lambda q:pg.evaluate(q); w=lambda t=250:pg.wait_for_timeout(t); n=f'{font}{H}'; sh=lambda k:pg.screenshot(path=f'shots/25{n}-{k}.png'); T=lambda t,pts:c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y} for x,y in pts]})
        J("()=>draw()"); sh('home'); print(n,'fits',J("()=>{const v=$('#view'),l=[...v.querySelectorAll('.ht')].at(-1).getBoundingClientRect(),nav=$('#nav').getBoundingClientRect();return [v.scrollHeight,v.clientHeight,'gap above tabs',Math.round(nav.top-l.bottom),'card',Math.round(l.width)+'x'+Math.round(l.height)]}"),J("()=>[...document.querySelectorAll('.ht')].filter(e=>e.scrollWidth>e.clientWidth||e.scrollHeight>e.clientHeight).length"))
        if H!=649: cx.close(); continue
        for k in ['a']:
            J(f"()=>{{S.ho=[];S.hd=[];draw()}}"); pg.tap('#hedit'); w(); sh('edit'+k)
            def drag(a,z):
                A=pg.locator(f'[data-hc="{a}"]').bounding_box(); Z=pg.locator(f'[data-hc="{z}"]').bounding_box(); x,y=A['x']+A['width']/2,A['y']+A['height']/2; X,Y=Z['x']+Z['width']/2,Z['y']+Z['height']/2
                T('touchStart',[(x,y)]); w(350)
                for i in range(1,13): T('touchMove',[(x+(X-x)*i/12,y+(Y-y)*i/12)]); w(16)
                w(300); T('touchEnd',[]); w(600)
            drag('sizeit','qty'); assert J("()=>HE.indexOf('sizeit')")==4,J("()=>HE.join()"); drag('conv','frac'); assert J("()=>HE.indexOf('conv')")==2,J("()=>HE.join()")
            pg.locator('[data-hrm="acad"]').tap(force=True); w(400); J("()=>{$('#view').scrollTop=1e5}"); pg.tap('#hadd'); w(); pg.locator('[data-mi]').first.tap(); w(); pg.tap('#hsav'); w(); assert J("()=>homeIds().at(-1)")=='acad'
        J("()=>{S.ho=[];S.hd=[];S.fav=['item-msc'];S.nt=[{id:'n1',t:'Title',g:'',b:'x',u:1}];save();go('settings')}"); w(); J("()=>{$('#view').scrollTop=1e5}"); w(2000); sh('set'); cx.close()
print(errs or 'no errors')
