import os
# taps everything at random and watches for errors, pages that overflow, or a stuck screen
from playwright.sync_api import sync_playwright
import random,sys
errs=[]; seen=set()
def run(seed,steps):
    random.seed(seed); log=[]
    with sync_playwright() as p:
        b=p.chromium.launch(); cx=b.new_context(viewport={'width':360,'height':649},has_touch=True,is_mobile=True,permissions=['clipboard-write','clipboard-read']); pg=cx.new_page()
        pg.on('pageerror',lambda e:errs.append((seed,log[-6:],str(e)[:300]))); pg.route('http*://**',lambda r:r.abort()); cx.on('page',lambda q:q.close() if q!=pg else None)
        pg.goto('file://'+os.getcwd()+'/index.html'); pg.wait_for_timeout(1800); pg.evaluate("()=>{const s=document.createElement('style');s.textContent='*{animation:none!important;transition:none!important}';document.head.append(s)}")
        roots=['home','homes','vers','help','pick','pals','pick','pick','conv','frac','site','settings','appear','help','saved','notes','library','sizeit','qty','dict','abbr','acad','rules','floors','add','outlet']
        for i in range(steps):
            if i%40==0: pg.evaluate("r=>{popShut();plShut();if(HE)HE=null;go(r)}",random.choice(roots)); pg.wait_for_timeout(30)
            if i%97==5 and pg.locator('#cpf').count(): pg.set_input_files('#cpf',random.choice(['t-tall.png','t-wide.png'])); pg.wait_for_timeout(120)
            t=pg.evaluate("""([a,b])=>{const top=document.querySelector('#pop')||document.querySelector('#cls')||document.querySelector('#app');let l=[...top.querySelectorAll('button,.selw,input:not([type=file]),#plw,#plv,#cpc,textarea')].filter(e=>{const r=e.getBoundingClientRect();return !e.disabled&&r.width&&getComputedStyle(e).pointerEvents!=='none'&&!e.closest('[hidden]')&&!e.closest('a')});if(!l.length)return null;const e=l[Math.floor(a*l.length)],r=e.getBoundingClientRect();const id=(e.id||'')+' '+JSON.stringify(e.dataset).slice(0,60)+' '+(e.getAttribute('aria-label')||e.textContent).slice(0,24);
              if(/INPUT|TEXTAREA/.test(e.tagName)){e.focus();const v=['','5','7 1/4','abc','#8a9a7b','Living Room','-3','<b>x'][Math.floor(b*8)];e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));if(b>.5)e.blur()}
              else{const x=r.left+r.width*(.1+.8*b),y=r.top+r.height*(.1+.8*((b*7)%1)),o={bubbles:true,clientX:x,clientY:y,pointerId:1};e.dispatchEvent(new PointerEvent('pointerdown',o));if(b>.7)e.dispatchEvent(new PointerEvent('pointermove',{...o,clientX:x+20,clientY:y+9}));e.dispatchEvent(new PointerEvent('pointerup',o));e.dispatchEvent(new MouseEvent('click',o))}
              return location.hash+' '+id}""",[random.random(),random.random()])
            log.append(t); seen.add((t or '').split('{')[0].strip())
            if random.random()<.04: log.append('BACK'); pg.evaluate("()=>onBack()")
            pg.wait_for_timeout(6)
            bad=pg.evaluate("""()=>{const o=[];if(document.documentElement.scrollWidth>360)o.push('wide');if(!document.querySelector('#view').children.length)o.push('blank');if(S.cl.some(x=>!/^#[0-9A-F]{6}$/.test(x[0])))o.push('bad colour '+JSON.stringify(S.cl));if(S.cn<S.cl.length||S.cn>10)o.push('count '+S.cn);if(S.cl.length>10)o.push('over 10');if(S.pl.some(p=>!p.n||!p.c.length))o.push('bad palette');if(new Set(S.pl.map(p=>p.id)).size!==S.pl.length)o.push('dup id');if(route()!==here())o.push('trail '+route()+' '+here());if(!TS[S.tab])o.push('tab');const pr=document.querySelector('#pop');if(pr){const r=pr.getBoundingClientRect();if(r.left<-1||r.right>361||r.top<0||r.bottom>650)o.push('menu off screen '+[r.left,r.top,r.right,r.bottom])}for(const e of document.querySelectorAll('#cls .card,#top button')){const r=e.getBoundingClientRect();if(r.right>361||r.left<-1||r.top<-1)o.push('off '+e.id)}return o}""")
            if bad: errs.append((seed,log[-5:],bad)); pg.evaluate("()=>{popShut();plShut();if(S.cl.length>10)S.cl.length=10}")
            if len(errs)>12: return
        b.close()
for s in range(int(sys.argv[1]),int(sys.argv[2])): run(s,700)
for e in errs[:12]: print(e)
print(len(errs),'problems;',len(seen),'kinds of control used')
