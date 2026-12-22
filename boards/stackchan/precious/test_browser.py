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
    def tap(x,y):
        page.mouse.move(box['x']+x/466*box['width'],box['y']+y/466*box['height'])
        page.mouse.down();page.wait_for_timeout(140);page.mouse.up();page.wait_for_timeout(210)
    for i in range(6):tap(233,233)
    tap(142,356);page.screenshot(path=str(args.screens/'01-starters.png'));second=snap();assert second!=first
    tap(215,320)
    for i in range(3):tap(233,230)
    page.wait_for_timeout(450);third=snap();assert third!=second;page.screenshot(path=str(args.screens/'02-hatched.png'))
    page.locator('#pause').click();assert page.locator('#pause').inner_text()=='繼續'
    page.locator('#save').click();page.wait_for_timeout(500)
    print('Storage:',page.locator('#status').inner_text())
    assert not errors,errors
    assert not external,external
    b.close()
    print('PASS: offline HTML/WASM boot, touch intro and starter, hatch, pause, explicit save; no network requests or JS errors.')
