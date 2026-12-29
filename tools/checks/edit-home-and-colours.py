import os
from playwright.sync_api import sync_playwright
import base64
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for font in ['Roboto','Inter']:
        cx=b.new_context(viewport={'width':360,'height':649},device_scale_factor=2,has_touch=True,is_mobile=True); pg=cx.new_page(); c=cx.new_cdp_session(pg)
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.route('http*://**',lambda r:r.abort())
        pg.goto('file://'+os.getcwd()+'/index.html'); pg.wait_for_timeout(1900)
        pg.add_style_tag(content=f"*{{font-family:'{font}'!important}}")
        sh=lambda n:pg.screenshot(path=f'shots/{font}-20{n}.png'); J=lambda c:pg.evaluate(c); w=lambda t=250:pg.wait_for_timeout(t)
        order=lambda:J("()=>homeIds().join()")
        assert order()=='sizeit,conv,pick,frac,qty,acad,dict,abbr,site'; sh('home')
        # edit home: drag by touch
        T=lambda t,pts:c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y} for x,y in pts]})
        pg.tap('#hedit'); w(); sh('edit')
        def drag(k,dy,n=12,hold=350):
            bx=pg.locator(f'[data-hc="{k}"]').bounding_box(); x,y=150,bx['y']+bx['height']/2; T('touchStart',[(x,y)]); w(hold)
            for i in range(1,n+1): T('touchMove',[(x,y+dy*i/n)]); w(16)
            return
        drag('conv',160); w(300); sh('drag'); T('touchEnd',[]); w(600); print(J("()=>HE.join()")); assert J("()=>HE.indexOf('conv')")>1
        J("()=>{$('#view').scrollTop=0}"); w(); pg.locator('[data-hrm]').first.tap(force=True); w(400); assert J("()=>HE.length")==8; J("()=>{$('#view').scrollTop=9e6}"); pg.tap('#hadd'); w(); sh('add'); pg.locator('[data-mi]').first.tap(); w(); assert J("()=>HE.length")==9
        print('back asks',J("()=>onBack()"),pg.locator('#hyes').count()); sh('ask'); pg.tap('#hno'); w(); assert order().startswith('sizeit,conv')
        pg.tap('#hedit'); w(); pg.locator('[data-hrm]').nth(4).tap(force=True); w(400); pg.tap('#hsav'); w(); assert 'qty' not in order(); pg.reload(); w(1900); pg.add_style_tag(content=f"*{{font-family:'{font}'!important}}"); assert 'qty' in order(); J("()=>{S.hd=[];S.ho=[];draw()}")
        pg.tap('#hedit'); w(); pg.tap('#nav [data-go=library]'); w(); assert J("()=>location.hash")=='#library'; pg.tap('#nav [data-go=home]'); w()
        # picker
        pg.tap('[data-go="pick"]'); w(); sh('empty'); pg.set_input_files('#cpf','t-tall.png'); w(600)
        bx=pg.locator('#cpc').bounding_box(); at=lambda fx,fy:pg.touchscreen.tap(bx['x']+bx['width']*fx,bx['y']+bx['height']*fy)
        for q in [(.2,.2),(.8,.2),(.8,.8)]: at(*q); w(120)
        print(J("()=>CP.rc.map(q=>q.hex)")); sh('pick'); print(J("()=>[$('#view').scrollHeight,$('#view').clientHeight]"),bx)
        pg.locator('[data-rc]').nth(2).tap(); w(); assert pg.inner_text('#cpr b')=='#C46A4F' and J("()=>CP.x/CP.cv.width")<.25; assert J("()=>CP.rc.length")==3; sh('back')
        pg.tap('#cpadd'); w(); assert J("()=>S.ct")=='g' and J("()=>S.cl[0]")==['#C46A4F',1]; w(1500); sh('pal'); print(J("()=>[$('#view').scrollHeight,$('#view').clientHeight]"))
        pg.tap('#plm'); w(); sh('menu'); pg.locator('[data-mi]').nth(4).tap(); w(); assert J("()=>S.cm")=='comp'
        pg.locator('[data-pled]').nth(1).tap(); w(); sh('wheel'); wb=pg.locator('#plw').bounding_box(); pg.touchscreen.tap(wb['x']+wb['width']*.5,wb['y']+4); w(); v1=pg.input_value('#plx'); vb=pg.locator('#plv').bounding_box(); pg.touchscreen.tap(vb['x']+vb['width']*.5,vb['y']+10); w(); print('wheel',v1,pg.input_value('#plx')); sh('wheel2'); val=pg.input_value('#plx'); pg.tap('#plok'); w(); assert J("()=>S.cl[1]")==[val,1]
        pg.tap('#plsave'); w(); assert pg.get_attribute('#pln','placeholder')=='Palette 1'; pg.tap('#plnok'); w(); assert J("()=>S.pl[0].n")=='Palette 1'
        J("()=>plOpen(S.pl[0].id)"); w(1700); pg.locator('[data-plmenu]').tap(); w(); sh('inmenu'); pg.locator('[data-mi]').nth(1).tap(); w(); assert J("()=>S.pl.length")==2 and J("()=>plTitle()")=='Palette 1 Copy (1)'
        for i in range(2): pg.tap('#plsave'); w(); pg.fill('#pln',''); pg.tap('#plnew'); w(); J('()=>plOpen(S.pl.at(-1).id)'); w()
        print(J("()=>S.pl.map(x=>x.n)"),J("()=>S.pn"))
        w(1500); pg.tap('#plout'); w(); 
        for l in ['col','row','sq','ci']: pg.tap(f'[data-pxs="l|{l}"]'); w(100); sh('x'+l)
        pg.tap('[data-pxt="t"]'); pg.tap('[data-pxt="h"]'); pg.tap('[data-pxs="l|col"]'); w(); sh('xbare'); pg.tap('[data-pxt="t"]'); pg.tap('[data-pxt="h"]'); print('back',J("()=>onBack()"),pg.locator('#cls').count())
        pg.tap('#plmine'); w(); sh('list'); bb=pg.locator('[data-pm]').first.bounding_box(); T('touchStart',[(150,bb['y']+80)]); w(600); T('touchEnd',[]); w(); sh('hold'); assert pg.locator('#pop').count()==1 and J("()=>location.hash")=='#pals'
        pg.locator('[data-mi]').last.tap(); w(); sh('del'); pg.locator('[data-pldrop]').tap(); w(); assert J("()=>S.pl.length")==3
        pg.locator('[data-plmenu]').first.tap(); w(); pg.locator('[data-mi]').nth(1).tap(); w(); pg.fill('#pln','Living Room'); pg.tap('#plnok'); w(); assert J("()=>S.pl.some(x=>x.n==='Living Room')")
        pg.locator('[data-plmenu]').first.tap(); w(); pg.locator('[data-mi]').nth(0).tap(); w(); assert J("()=>location.hash")=='#pick'
        pg.tap('#plsave'); w(); pg.fill('#pln',''); pg.tap('#plnew'); w(); print('after delete',J("()=>S.pl.map(x=>x.n)"))
        # other drop-downs
        pg.evaluate("()=>{location.hash='conv'}"); w(); sh('conv'); pg.locator('.selw').first.tap(); w(); sh('convm'); pg.locator('[data-mi]').nth(2).tap(); w(); print('conv',J("()=>CV().c")); pg.locator('.selw').nth(1).tap(); w(); pg.locator('[data-mi]').nth(1).tap(); w()
        pg.evaluate("()=>{location.hash='frac'}"); w(); sh('frac'); pg.locator('.selw').first.tap(); w(); sh('fracm'); pg.locator('[data-mi]').nth(1).tap(); w(); print('frac',J("()=>FC().r[1].o"))
        cx.close()
print(errs or 'no errors')
