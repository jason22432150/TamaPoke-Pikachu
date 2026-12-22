#!/usr/bin/env python3
"""Exercise the downloadable HTML offline. No monitor, device, or LAN access."""
import argparse,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('html',type=Path);p.add_argument('screens',type=Path);args=p.parse_args()
args.screens.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    path=os.environ.get('CHROME_BIN') or shutil.which('google-chrome')
    b=pw.chromium.launch(executable_path=path,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=b.new_context(viewport={'width':450,'height':680})
    page=ctx.new_page();errors=[];external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if r.url.startswith(('https:','http:')) else None)
    page.goto(args.html.resolve().as_uri());page.wait_for_function('!document.querySelector("#pause").disabled')
    page.wait_for_timeout(1600)
    def snap():return page.locator('canvas').evaluate('el=>el.toDataURL()')
    first=snap();box=page.locator('canvas').bounding_box()
    def phys(n):return (n*239+232)//465+.5
    def tap(x,y):
        page.mouse.move(box['x']+phys(x)/320*box['width'],box['y']+phys(y)/240*box['height'])
        page.mouse.down();page.wait_for_timeout(140);page.mouse.up();page.wait_for_timeout(210)
    for i in range(6):tap(233,233)
    tap(142,356);page.screenshot(path=str(args.screens/'01-starters.png'));second=snap();assert second!=first
    tap(215,320)
    for i in range(3):tap(233,230)
    page.wait_for_timeout(450);third=snap();assert third!=second;page.screenshot(path=str(args.screens/'02-hatched.png'))
    # Click the care action, not a synthetic gallery. Match the pixels of the actual
    # game canvas to all four independently defined records at their real RLE bounds.
    from icon_art import render,rle,RGB565
    tap(39,419)
    snap_names=['ART_FEED_RED','ART_UI_FOOD','ART_FEED_GREEN','ART_FEED_CANDY']
    expected=[]
    for i,(name,w,h) in enumerate(zip(snap_names,[44,38,36,30],[44,36,34,40])):
        g=render(name);buf=rle(g,w,h);q=0
        for count,index in zip(buf[::2],buf[1::2]):
            if index!=255:
                c=RGB565[index];rgb=[((c>>11)*255)//31,(((c>>5)&63)*255)//63,((c&31)*255)//31]
                for j in range(q,q+count):
                    expected.append([134+i*66-w//2+j%w,317+h//2-h+j//w,*rgb])
            q+=count
    # The shipped frame is the LCD's exact 320×240 pixels. Compare every sample
    # the shared K151 nearest-neighbour mapper takes from the four icons.
    scene={(x,y):(r,g,b) for x,y,r,g,b in expected};expected=[]
    for py in range(240):
        for px in range(240):
            k=((px*465+119)//239,(py*465+119)//239)
            if k in scene:expected.append([px,py,*scene[k]])
    assert len(expected)>800
    def food_pixels(samples):
        return page.locator('canvas').evaluate("""(el,samples)=>{const d=el.getContext('2d').getImageData(0,0,320,240).data;return samples.filter(([x,y,r,g,b])=>{let k=4*(y*320+x);return d[k]===r&&d[k+1]===g&&d[k+2]===b}).length}""",samples)
    match=food_pixels(expected);assert match==len(expected),(match,len(expected))
    page.screenshot(path=str(args.screens/'03-food-menu.png'))
    print('Food popup: all',match,'opaque pixels match the four original semantic sprites.')
    tap(134,317)
    page.locator('#pause').click();assert page.locator('#pause').inner_text()=='繼續'
    page.locator('#save').click();page.wait_for_timeout(500)
    print('Storage:',page.locator('#status').inner_text())
    assert not errors,errors
    assert not external,external
    b.close()
    print('PASS: offline HTML/WASM boot, touch intro and starter, hatch, pause, explicit save; no network requests or JS errors.')
