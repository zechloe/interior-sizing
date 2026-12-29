import os
# saving, starting new, colour count, removing, copy names, leaving, and coming back after the app closes
import http.server,threading
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',8131),Q); threading.Thread(target=s.serve_forever,daemon=True).start()
U='http://127.0.0.1:8131/index.html'; errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for font in ['Roboto','Inter']:
        cx=b.new_context(viewport={'width':360,'height':649},device_scale_factor=2,has_touch=True,is_mobile=True)
        def new(u=U):
            pg=cx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(u); pg.wait_for_timeout(2300); pg.add_style_tag(content=f"*{{font-family:'{font}'!important}}"); return pg
        pg=new(); J=lambda c:pg.evaluate(c); w=lambda t=250:pg.wait_for_timeout(t); sh=lambda n:pg.screenshot(path=f'shots/30{font}-{n}.png'); R=lambda:J('()=>route()'); tap=lambda q:(pg.tap(q),w())
        cl=lambda:J('()=>S.cl.map(x=>x[0])'); names=lambda:J('()=>S.pl.map(x=>x.n)')
        tap('[data-go=pick]'); tap('[data-set=ct][data-val=g]'); assert cl()==[]; sh('blank')
        tap('#plm'); sh('menu'); pg.locator('[data-mi]').nth(4).tap(); w(); assert J('()=>S.cm')=='comp' and cl()==[]
        tap('#plnum'); sh('count'); pg.locator('[data-mi]').nth(1).tap(); w(); assert pg.locator('.ple').count()==4
        tap('#plgen'); assert len(cl())==4; first=cl(); sh('made')
        # save, page is blank, second save is a second palette
        tap('#plsave'); sh('save'); tap('#plnok'); w(1800); assert cl()==[] and names()==['Palette 1'],names(); sh('aftersave')
        tap('#plgen'); pg.locator('[data-pllk]').first.tap(); w(); tap('#plgen'); second=cl(); tap('#plsave'); tap('#plnok'); assert names()==['Palette 1','Palette 2']; assert J('()=>S.pl.map(p=>p.c.map(x=>x[0]))')==[first,second]
        w(1700)
        # more and fewer colours
        tap('#plgen'); a=cl(); pg.locator('[data-pllk]').nth(1).tap(); w(); lk=J('()=>S.cl.map(x=>x[1])')
        tap('#plnum'); pg.locator('[data-mi]').nth(5).tap(); w(); assert cl()[:4]==a and len(cl())==8 and J('()=>S.cl.map(x=>x[1])')==lk+[0]*4; tap('#plundo'); assert cl()==a and J('()=>[S.cn,S.cl.map(x=>x[1])]')==[4,lk]
        tap('#plnum'); pg.locator('[data-mi]').nth(0).tap(); w(); assert len(cl())==3 and a[1] in cl()
        tap('#plnum'); pg.locator('[data-mi]').nth(7).tap(); w(); assert len(cl())==10; J("()=>{$('#view').scrollTop=9e9}"); w(); sh('ten'); J("()=>{$('#view').scrollTop=0}"); tap('#plundo'); assert len(cl())==3
        # remove with a question
        c=cl(); pg.locator('[data-plrm]').nth(1).tap(); w(); sh('remove'); tap('#ano'); assert cl()==c; pg.locator('[data-plrm]').nth(1).tap(); w(); tap('#ayes'); assert cl()==[c[0],c[2]]; tap('#plundo'); assert cl()==c
        for i in range(3): pg.locator('[data-plrm]').first.tap(); w(); tap('#ayes')
        assert cl()==[]; tap('#plundo'); assert len(cl())==1; tap('#plbin'); sh('bin'); tap('#ano'); assert cl()==[]; tap('.ple'); w(); sh('own'); tap('#plok'); pg.locator('.ple').first.tap(); w(); tap('#plok'); assert len(cl())==2; sh('part')
        # close the app and come back
        keep=cl(); pg.close(); pg=new(); assert R()=='pick' and cl()==keep and J('()=>S.pd')==1; sh('back')
        # leaving asks; outside the question stays; discard; undo brings it back
        tap('#plmine'); sh('leave'); pg.touchscreen.tap(180,100); w(); assert R()=='pick' and cl()==keep
        tap('#nav [data-go=library]'); tap('#ano'); assert R()=='library' and cl()==[]; tap('#nav [data-go=home]'); print(R()); 
        if R()!='pick': tap('[data-go=pick]')
        tap('#plundo'); assert cl()==keep; assert J('()=>onBack()')=='stay'; w(); tap('#ayes'); assert R()=='home' and names()[-1]=='Palette 3' and cl()==[]; w(1700)
        # edit a saved one
        tap('[data-go=pick]'); tap('#plmine'); assert R()=='pals'; pg.locator('[data-plopen]').last.tap(); w(); assert R()=='pick'; n0=J('()=>plTitle()'); print('open',n0); sh('open')
        pg.locator('[data-pled]').first.tap(); w(); pg.fill('#plx','#123456'); pg.keyboard.press('Enter'); w(400); 
        if pg.locator('#plok').count(): tap('#plok')
        assert cl()[0]=='#123456'; tap('#plsave'); sh('update'); tap('#plnew'); assert names()[-1]=='Palette 1 Copy (1)' and cl()==[]; w(1700)
        # copies
        tap('#plmine')
        for i in range(3): pg.locator('[data-plmenu]').last.tap(); w(); pg.locator('[data-mi]',has_text='Duplicate').tap(); w(400)
        print(names()); id=J("()=>S.pl.find(x=>/Copy \\(2\\)/.test(x.n)).id"); J(f"()=>plMenu('{id}',$('#back'))"); w(); pg.locator('[data-mi]',has_text='Duplicate').tap(); w(); assert names()[-1].endswith(' Copy (5)') and names()[-1].count('Copy')==1; w(1700); sh('pals')
        tap('#back'); assert R()=='pick' and cl()==[]
        # the image stays
        tap('[data-set=ct][data-val=p]'); pg.set_input_files('#cpf','t-tall.png'); w(700); bx=pg.locator('#cpc').bounding_box()
        for fx,fy in [(.2,.2),(.8,.8)]: pg.touchscreen.tap(bx['x']+bx['width']*fx,bx['y']+bx['height']*fy); w(150)
        sh('image'); print('fits',J("()=>[$('#view').scrollHeight,$('#view').clientHeight]")); rc=J('()=>CP.rc.map(q=>q.hex)'); at=J('()=>[CP.x,CP.y]'); hx=J("()=>$('#cpr').dataset.copy")
        pg.close(); pg=new(); w(500); assert R()=='pick' and J('()=>CP.rc.map(q=>q.hex)')==rc and J('()=>[CP.x,CP.y]')==at and J("()=>$('#cpr').dataset.copy")==hx
        tap('#nav [data-go=notes]'); assert R()=='notes'; pg.close(); pg=new(); assert R()=='home'; tap('[data-go=pick]'); w(300); assert pg.locator('#cpc').count()==1
        tap('#cpx'); sh('closeimage'); tap('#ayes'); assert pg.locator('#cpc').count()==0; pg.reload(); w(2300); assert R()=='pick' and pg.locator('#cpc').count()==0 and pg.locator('.cpe span').count()==1
        cx.close()
        # coming from 1.3.0
        for st,want in [({'cl':[['#111111',0]]*5,'cp':'','pl':[]},(5,1)),({'cl':[['#111111',0]],'cp':'a','pl':[{'id':'a','n':'P','c':[['#111111',1]],'u':1}]},(0,0)),({'cl':[],'cp':'','pl':[]},(0,0))]:
            c2=b.new_context(viewport={'width':360,'height':649}); q=c2.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(U); q.wait_for_timeout(500); q.evaluate("o=>{localStorage.setItem('interior-sizing-1',JSON.stringify({ver:6,c31:1,...o}))}",st); q.reload(); q.wait_for_timeout(1800); r=q.evaluate('()=>[S.cl.length,S.pd,S.cn,S.pl.length]'); assert tuple(r[:2])==want,r; c2.close()
print(errs or 'no errors')
