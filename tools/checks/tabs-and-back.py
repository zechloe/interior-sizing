import os
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for font in ['Roboto','Inter']:
        cx=b.new_context(viewport={'width':360,'height':649},device_scale_factor=2,has_touch=True,is_mobile=True); pg=cx.new_page()
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.route('http*://**',lambda r:r.abort())
        pg.goto('file://'+os.getcwd()+'/index.html'); pg.wait_for_timeout(1900); pg.add_style_tag(content=f"*{{font-family:'{font}'!important}}")
        J=lambda c:pg.evaluate(c); w=lambda t=200:pg.wait_for_timeout(t); sh=lambda n:pg.screenshot(path=f'shots/{font}-21{n}.png'); R=lambda:J("()=>route()"); nav=lambda t:(pg.tap(f'#nav [data-go={t}]'),w())
        sh('home'); pg.tap('[data-go=pick]'); w(); pg.tap('[data-set=ct][data-val=g]'); w(); sh('pal'); pg.tap('#plmine'); w(); assert R()=='pals'
        nav('saved'); assert R()=='saved'; sh('saved'); nav('home'); assert R()=='pals' and J("()=>S.tab")=='home'; pg.tap('#back'); w(); assert R()=='pick'; pg.tap('#back'); w(); assert R()=='home'
        pg.evaluate("()=>{$('#view').scrollTop=300}"); pg.evaluate("()=>go('conv')"); w(); nav('library'); J("()=>{$('#view').scrollTop=500}"); pg.evaluate("()=>go('item-'+all()[0].id)") ; w(); r=R(); nav('home'); assert R()=='conv'; nav('library'); assert R()==r; assert J("()=>onBack()")=='stay'; w(); assert R()=='library' and J("()=>$('#view').scrollTop")==500; 
        nav('home'); pg.tap('#back'); w(); assert R()=='home' ; assert J("()=>onBack()")=='exit'
        pg.evaluate("()=>go('sizeit')"); w(); nav('home'); assert R()=='home','same tab goes to its first page'
        # note removed when empty, note kept when written, delete returns to list
        nav('notes'); pg.tap('#nnew'); w(); assert R().startswith('note-'); nav('home'); nav('notes'); assert R()=='notes',R(); pg.tap('#nnew'); w(); pg.fill('#nt','Title'); w(); nav('saved'); nav('notes'); assert R().startswith('note-'); sh('note'); pg.tap('[data-ndel]'); pg.tap('[data-ndel]'); w(); assert R()=='notes' and J("()=>S.nt.length")==0
        # own entry
        nav('saved'); pg.evaluate("()=>go('add')"); w(); nav('home'); nav('saved'); assert R()=='add'; print('add ids',J("()=>[...document.querySelectorAll('#view input,#view button')].map(e=>e.id).filter(Boolean).join()")); pg.tap('#ocan'); w(); assert R()=='saved'
        # hidden cards are still found
        nav('home'); J("()=>{S.hd=['conv','pick','frac','qty','acad','dict','abbr','site','sizeit'].slice(0,8);draw()}"); bad=[]
        for q,k in [('unit converter','conv'),('colours','pick'),('fraction','frac'),('quantities','qty'),('autocad help','acad'),('spec sheet','dict'),('abbreviations','abbr'),('checklist','site'),('paint','paint')]:
            pg.fill('#q',q); w(80); 
            if not pg.locator(f'#out [data-go="{k}"]').count(): bad.append(k)
        print('not found',bad); pg.fill('#q',''); J("()=>{S.hd=[];draw()}")
        for r in ['settings','site','frac','dict','acad','abbr','outlet','rules','item-mpe','lights','pals']:
            pg.evaluate("r=>go(r)",r); w(80); o=J("()=>{const h=$('#top h1'),n=[...document.querySelectorAll('#top h1~.ib')];return [h.scrollWidth>h.clientWidth+1||h.offsetHeight>54,n.length]}"); 
            if o[0]: print('title tight',r,o)
        sh('last'); pg.evaluate("()=>go('dict')"); w(); sh('dict'); cx.close()
print(errs or 'no errors')
