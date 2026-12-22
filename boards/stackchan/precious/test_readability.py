"""Exercise real desktop/mobile layouts and game text through the existing browser UI."""
from pathlib import Path
import argparse,os,re,base64
from playwright.sync_api import sync_playwright
arg=argparse.ArgumentParser();arg.add_argument('html',type=Path);arg.add_argument('out',type=Path);a=arg.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME_BIN'],args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1280,'height':900});err=[];net=[]
 page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.goto(a.html.resolve().as_uri());page.wait_for_function('!document.querySelector("#pause").disabled')
 c=page.locator('canvas');page.wait_for_timeout(1600)
 assert c.bounding_box()['width']==640,c.bounding_box()
 def pp(n):return (n*239+232)//465+.5
 def tap(x,y):
  return physical(pp(x),pp(y))
 def physical(x,y):
  c.scroll_into_view_if_needed();p=c.bounding_box();page.mouse.move(p['x']+x*p['width']/320,p['y']+y*p['height']/240);page.mouse.down();page.wait_for_timeout(125);page.mouse.up();page.wait_for_timeout(185)
 def swipe(x,y,x2,y2):
  p=c.bounding_box();ax=lambda xx:p['x']+pp(xx)*p['width']/320;ay=lambda yy:p['y']+pp(yy)*p['height']/240
  page.mouse.move(ax(x),ay(y));page.mouse.down();page.wait_for_timeout(90);page.mouse.move(ax(x2),ay(y2),steps=12);page.wait_for_timeout(95);page.mouse.up();page.wait_for_timeout(350)
 def shot(name):
  scene={'intro':'Start','home':'Home','food':'Food','training':'Training','map':'Map','profile':'Profile','bag':'Bag','team':'Team','box':'Box','settings':'Settings','dialog':'Dialog','settings-tw':'設定','mobile':'設定','encounter':'招式','battle':'招式','activities':'Activity','mining':'Mining','mining-hit':'Mining'}[name]
  page.wait_for_function("(v)=>document.querySelector('#readerText').textContent.startsWith('['+v+']')",arg=scene,timeout=10000)
  page.screenshot(path=str(a.out/(name+'.png')))
  (a.out/(name+'-canvas.png')).write_bytes(base64.b64decode(c.evaluate('e=>e.toDataURL()').split(',')[1]))
  assert c.evaluate('e=>e.width===320 && e.height===240')
  if name in ('profile','bag','settings','team','box','activities','mining','intro','food','map','training'):
   # The old black outer corners must never reappear on the main play pane.
   pix=c.evaluate('e=>{const g=e.getContext("2d");return [[3,3],[235,3],[3,235],[235,235]].map(([x,y])=>Array.from(g.getImageData(x,y,1,1).data).slice(0,3))}')
   assert all(max(z)>4 for z in pix),(name,pix)
  print(name,repr(reader()[:280]),flush=True)
 def reader():return page.locator('#readerText').inner_text(timeout=3000)
 shot('intro')
 assert '[Start]' in reader()
 for _ in range(6):tap(233,233)
 tap(142,356);tap(215,320)
 for _ in range(3):tap(233,230)
 page.wait_for_timeout(350);shot('home')
 assert 'PIKACHU' in reader().upper(),reader()
 page.locator('#zoom').select_option('1');assert c.bounding_box()['width']==320
 page.locator('#zoom').select_option('2');assert c.bounding_box()['width']==640
 page.locator('#zoom').select_option('auto')
 # Drive the real landscape side rail, genuine training selection, food and map.
 tap(39,419);shot('food');tap(134,317);page.wait_for_timeout(500)
 tap(116,419);shot('training');assert '[Training]' in reader();physical(279,62);page.wait_for_timeout(240)
 physical(279,99);shot('map');assert 'KANTO' in reader() and 'REGION GUIDE' in reader();physical(279,64)
 physical(279,62);shot('profile')
 assert 'BOND' in reader() and 'PIKACHU' in reader(),reader()
 # Swipe down from the card or tap the card's close path, then enter settings.
 for _ in range(3):swipe(350,200,120,200)
 shot('bag')
 assert 'BAG' in reader() and 'Balls' in reader(),reader()
 physical(279,102);shot('team');tap(312,81);shot('box');assert 'BOX 1/32' in reader()
 physical(279,136);physical(279,138);shot('settings')
 tap(233,309);shot('dialog');assert '[Dialog]' in reader() and 'NO' in reader().upper() and 'SET TIME' not in reader();tap(320,295)
 # Network/keyboard contents must never be included in the browser reading area.
 tap(121,359);page.wait_for_function("document.querySelector('#readerText').textContent.includes('沒有可顯示的文字')",timeout=4000);swipe(230,310,230,115)
 # Default is EN. The game cycles through FR DE IT PT JA KO RU TW.
 for _ in range(10):
  if re.search(r'\bTW\b',reader()):break
  tap(375,309)
 shot('settings-tw');assert re.search(r'[\u3400-\u9fff]',reader()),reader()
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200)
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 assert c.bounding_box()['width']<390;shot('mobile')
 page.set_viewport_size({'width':1280,'height':900})
 tap(233,362);tap(194,419);page.wait_for_timeout(4100);shot('encounter')
 before=reader();physical(279,102);page.wait_for_function("v=>document.querySelector('#readerText').textContent!==v",arg=before,timeout=5000);shot('battle')
 assert 'PP' in reader() and '皮卡丘' in reader() and re.search(r'Lv\d+',reader()),reader()
 # A second new game can mine without mutating the battle or injecting save state.
 # Use a new private browser context.
 ctx=b.new_context(viewport={'width':1280,'height':900});page=ctx.new_page();page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.goto(a.html.resolve().as_uri());page.wait_for_function('!document.querySelector("#pause").disabled');page.wait_for_timeout(1600);c=page.locator('canvas')
 for _ in range(6):tap(233,233)
 tap(142,356);tap(215,320)
 for _ in range(3):tap(233,230)
 tap(272,419);shot('activities');tap(233,314);shot('mining')
 assert '[Mining]' in reader() and re.search(r'\d+ left',reader()),reader()
 tap(208,169);shot('mining-hit');assert '[Mining]' in reader()
 assert not err and not net,(err,net)
 b.close()
