import os
from playwright.sync_api import sync_playwright
import base64,io,random
from PIL import Image
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    cx=b.new_context(viewport={'width':360,'height':649},device_scale_factor=2,has_touch=True,is_mobile=True,permissions=['clipboard-read','clipboard-write']); pg=cx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route('http*://**',lambda r:r.abort())
    J=lambda c,*a:pg.evaluate(c,*a); w=lambda t=200:pg.wait_for_timeout(t); sh=lambda n:pg.screenshot(path=f'shots/22{n}.png')
    pg.goto('file://'+os.getcwd()+'/index.html'); w(1800)
    # saved data of 1.2.0
    old={'ver':6,'bgc':'plum','cdc':'berry','mbc':'butter','abc':'lilac','fav':['item-msc','frac'],'nt':[{'id':'n1','t':'Title','g':'','b':'Text','u':1766000000000}],'tab':'notes'}
    J("o=>localStorage.setItem('interior-sizing-1',JSON.stringify(o))",old); pg.reload(); w(1900)
    a=J("()=>S"); assert all(a[k]==old[k] for k in old if k not in('tab',)) and a['pl']==[] and a['px']['l']=='col',a; assert J("()=>S.tab")=='home'
    # hex exactness on noise, converted through the wheel maths both ways
    bad=J("()=>{let n=0;for(let i=0;i<20000;i++){const h=hexOf([Math.random()*255,Math.random()*255,Math.random()*255]);if(fromHsv(...toHsv(h))!==h)n++}return n}"); print('wheel round trip wrong:',bad)
    im=Image.new('RGB',(200,150)); random.seed(3); im.putdata([(random.randrange(256),random.randrange(256),random.randrange(256)) for _ in range(30000)]); im.save('t-noise.png'); im.rotate(0).save('t-exif.jpg',quality=95,exif=(lambda e:(e.__setitem__(274,6),e)[1])(Image.Exif()))
    pg.tap('[data-go=pick]'); w(); pg.set_input_files('#cpf','t-noise.png'); w(500); wrong=0
    for i in range(40):
        bx=pg.locator('#cpc').bounding_box(); pg.touchscreen.tap(bx['x']+random.random()*(bx['width']-1),bx['y']+random.random()*(bx['height']-1)); w(30); x,y,h=J("()=>[CP.x,CP.y,$('#cpr').dataset.copy]"); wrong+='#%02X%02X%02X'%im.getpixel((x,y))!=h
    print('picker wrong:',wrong,'recent kept:',J("()=>CP.rc.length")); sh('noise')
    J("()=>{$('#cprc').scrollLeft=300}"); pg.locator('[data-rc]').nth(9).tap(); w(); q=J("()=>[CP.rc[9].hex,$('#cpr').dataset.copy,$('#cprc').scrollLeft]"); assert q[0]==q[1] and q[2]>0,q
    pg.tap('#cpcopy'); w(); assert J("()=>navigator.clipboard.readText()")==q[1]; print('toast',pg.inner_text('#toast'))
    pg.set_input_files('#cpf','t-exif.jpg'); w(500); print('turned photo',J("()=>[CP.cv.width,CP.cv.height,CP.rc.length]")); im2=Image.new('RGBA',(100,100),(0,0,0,0)); im2.save('t-clear.png'); pg.set_input_files('#cpf','t-clear.png'); w(400); pg.touchscreen.tap(180,300); w(); pg.tap('#cpadd'); w(); assert J("()=>S.ct")=='p'; print('see-through',pg.inner_text('#cpr b')); open('t-bad.png','wb').write(b'nope'); pg.set_input_files('#cpf','t-bad.png'); w(300); print('bad file:',pg.inner_text('#toast'))
    # palette look in other colours, long names, ten colours
    pg.tap('[data-set=ct][data-val=g]'); w(); J("()=>{while(S.cl.length<10)S.cl.push([like('#8A9A7B').toUpperCase(),1]);S.pl=[{id:'a',n:'A Very Long Palette Name That Goes On for the Whole Living Room and Hall',c:S.cl.map(x=>[...x]),u:1}];S.cp='a';S.cn=10;draw()}"); w(1700); sh('ten'); pg.tap('#pladd'); w(); print(pg.inner_text('#toast'))
    pg.tap('#plout'); w()
    for l in ['col','row','sq','ci']: pg.tap(f'[data-pxs="l|{l}"]'); w(80); u=J("()=>{const c=document.createElement('canvas');plPaint(c,plP,2000);return c.toDataURL()}"); Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').resize((500,300)).save(f'shots/22x{l}.png')
    sh('exp'); J("()=>plShut()"); pg.locator('[data-plmenu]').tap(); w(); sh('menu'); J("()=>popShut()"); J("()=>{S.pd=0;go('pals')}"); w(); sh('pals')
    J("()=>plOpen('a')"); w(); pg.locator('[data-pled]').first.tap(); w(); sh('wheel'); pg.tap('#pldel'); w(); pg.tap('#ayes'); w(); assert J("()=>S.cl.length")==9
    # typing with the keyboard up: the box sits right above it
    pg.locator('[data-pled]').first.tap(); w(); J("()=>onKeys(true)"); pg.set_viewport_size({'width':360,'height':330}); pg.tap('#plx'); w(); sh('keys'); bx=pg.locator('#plx').bounding_box(); print('box above keyboard',330-bx['y']-bx['height']); pg.keyboard.type('C46A4F'); pg.keyboard.press('Enter'); w(); assert J("()=>S.cl[0][0]")=='#C46A4F'; J("()=>onKeys(false)"); pg.set_viewport_size({'width':360,'height':649}); w()
    # one colour left: nothing to move, and Generate says why it can't
    J("()=>{S.cl=[['#8A9A7B',1]];S.cn=1;draw()}"); pg.locator('[data-pled]').first.tap(); w(); assert pg.locator('[data-plmv="1"]').is_disabled(); pg.tap('#plok'); w(); pg.tap('#plgen'); w(); print(pg.inner_text('#toast'),J("()=>S.cl.length"))
    J("()=>{S.pd=0;go('help')}"); w(); pg.set_viewport_size({'width':360,'height':2600}); w(); sh('help'); cx.close()
print(errs or 'no errors')
