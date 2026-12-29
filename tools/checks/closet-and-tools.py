import os
import json,sys,itertools
from playwright.sync_api import sync_playwright
URL='file://'+os.getcwd()+'/index.html'
errs=[]
def run(font,tag,shoot):
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':360,'height':649},device_scale_factor=2)
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        pg.route('http*://**',lambda r:r.abort())
        pg.goto(URL)
        old={'ver':4,'bgc':'S','cdc':'C','v':{'kW':96,'kH':96},'o':{'kt':'d'},'fav':['item-msc'],'my':{'mpes2':28,'clcs7':11},'notes':{},'unit':'ft','also':'in'}
        pg.evaluate("o=>localStorage.setItem('interior-sizing-1',JSON.stringify(o))",old); pg.reload(); pg.wait_for_timeout(1800)
        pg.add_style_tag(content=f":root{{--head:'{font}'!important}} *{{font-family:'{font}'!important}}")
        def go(r,name,settings=None):
            if settings: pg.evaluate("s=>{for(const k in s.v)S.v[k]=s.v[k];for(const k in s.o)S.o[k]=s.o[k]}",settings)
            pg.evaluate("r=>{location.hash=r;draw()}",r); pg.wait_for_timeout(250)
            over=pg.evaluate("""()=>{const out=[];if(document.documentElement.scrollWidth>360)out.push('page wide '+document.documentElement.scrollWidth);
              for(const s of document.querySelectorAll('svg')){const t=[...s.querySelectorAll('text')].map(e=>[e.textContent,e.getBoundingClientRect()]),B=s.getBoundingClientRect();
              t.forEach(([a,r],i)=>{if(r.left<B.left-1||r.right>B.right+1)out.push('svg out '+a);t.slice(i+1).forEach(([c,q])=>{if(r.width&&q.width&&r.left<q.right-1&&q.left<r.right-1&&r.top<q.bottom-2&&q.top<r.bottom-2)out.push('overlap '+a+' | '+c)})})}
              return out}""")
            if over: errs.append(f'{tag} {name} {over}')
            if shoot:
                h=pg.evaluate("()=>{const v=document.querySelector('#view')||document.scrollingElement;return v.scrollHeight-v.clientHeight+649}")
                pg.set_viewport_size({'width':360,'height':max(649,min(h,2600))}); pg.screenshot(path=f'shots/{tag}-{name}.png'); pg.set_viewport_size({'width':360,'height':649})
            return pg.evaluate("()=>document.body.innerText")
        print(tag,'migrated',pg.evaluate("()=>JSON.stringify([S.ver,S.bgc,S.cdc,S.fav,S.my,S.v.kW,S.o.kt])"))
        for i in ['fr2','msc','mva','clc','mpe','mgb']: go('item-'+i,i)
        go('settings','settings'); go('rules','rules')
        for t,H in itertools.product(['d','s','l'],[96,108,90,92,84,78,72,60]):
            for W in [96,24]:
                txt=go('closet',f'closet-{t}-{H}-{W}',{'v':{'kW':W,'kH':H},'o':{'kt':t}})
                if H in (96,84,72) and W==96: print(tag,t,H,[l for l in txt.split('\n') if 'AFF' in l or '"' in l][:10])
        go('swing','swing',{'v':{},'o':{}})
        go('rug','rug',{'v':{'rL':168,'rW':144},'o':{}})
        b.close()
run('Roboto','rob',True); run('Inter','int',True)
print('\n'.join(sorted(set(errs))) or 'no problems')
