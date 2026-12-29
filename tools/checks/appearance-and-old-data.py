import os
from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for font in ['Roboto','Inter']:
        pg=b.new_page(viewport={'width':360,'height':649},device_scale_factor=2)
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.route('http*://**',lambda r:r.abort())
        pg.goto('file://'+os.getcwd()+'/index.html')
        for old in [{'ver':5,'bgc':'N','cdc':'N','fav':['item-msc'],'my':{'mpes2':28}},{'ver':5,'bgc':'S','cdc':'C','fav':['item-msc']},{'ver':2,'fav':['item-msc']}]:
            pg.evaluate("o=>localStorage.setItem('interior-sizing-1',JSON.stringify(o))",old); pg.reload(); pg.wait_for_timeout(1700)
            print(pg.evaluate("()=>JSON.stringify([S.ver,S.bgc,S.cdc,S.mbc,S.abc,S.fav,S.my])"))
        pg.add_style_tag(content=f"*{{font-family:'{font}'!important}}")
        pg.evaluate("()=>location.hash='settings'"); pg.wait_for_timeout(300); pg.screenshot(path=f'shots/{font}-set.png')
        pg.click('[data-go="appear"]'); pg.wait_for_timeout(300); pg.screenshot(path=f'shots/{font}-pp.png')
        print(pg.evaluate("()=>{const v=document.querySelector('#view');return [v.scrollHeight,v.clientHeight,document.documentElement.scrollWidth,[...document.querySelectorAll('.ap h3,.pals span,.ap .sub')].filter(e=>e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().height>50&&e.tagName!='SPAN').map(e=>e.textContent)]}"))
        for n in ['Butter and Slate','Blueberry and Cream','Fig and Honey','Plain and Quiet']:
            pg.click(f'[data-pal="{n}"]'); pg.wait_for_timeout(150)
            if font=='Roboto':
                pg.screenshot(path=f'shots/pal-{n[0]}.png'); pg.evaluate("()=>{location.hash='item-mpe';draw()}"); pg.wait_for_timeout(200); pg.screenshot(path=f'shots/item-{n[0]}.png'); pg.evaluate("()=>{location.hash='appear';draw()}"); pg.wait_for_timeout(200)
        pg.click('[data-sw="mbc"][data-by="1"]'); print(pg.evaluate("()=>[S.mbc,document.querySelector('#view h2').innerText]"))
        pg.click('#back'); pg.wait_for_timeout(200); print(pg.evaluate("()=>location.hash"))
        pg.close()
print(errs or 'no errors')
