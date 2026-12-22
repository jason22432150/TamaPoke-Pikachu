"""Exercise real desktop/mobile layouts and game text through the existing browser UI."""
from pathlib import Path
import argparse,os,re,base64
from playwright.sync_api import sync_playwright
arg=argparse.ArgumentParser();arg.add_argument('html',type=Path);arg.add_argument('out',type=Path);arg.add_argument('--baseline',action='store_true');a=arg.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROME_BIN'],args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1280,'height':900});err=[];net=[]
 page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:net.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.goto(a.html.resolve().as_uri());page.wait_for_function('!document.querySelector("#pause").disabled')
 c=page.locator('canvas');page.wait_for_timeout(1600)
 if not a.baseline:assert c.bounding_box()['width']==466,c.bounding_box()
 def tap(x,y):
  c.scroll_into_view_if_needed();p=c.bounding_box();page.mouse.move(p['x']+x*p['width']/466,p['y']+y*p['height']/466);page.mouse.down();page.wait_for_timeout(125);page.mouse.up();page.wait_for_timeout(185)
 def swipe(x,y,x2,y2):
  p=c.bounding_box();ax=lambda xx:p['x']+xx*p['width']/466;ay=lambda yy:p['y']+yy*p['height']/466
  page.mouse.move(ax(x),ay(y));page.mouse.down();page.wait_for_timeout(90);page.mouse.move(ax(x2),ay(y2),steps=12);page.wait_for_timeout(95);page.mouse.up();page.wait_for_timeout(350)
 def shot(name):
  page.screenshot(path=str(a.out/(name+'.png')))
  (a.out/(name+'-canvas.png')).write_bytes(base64.b64decode(c.evaluate('e=>e.toDataURL()').split(',')[1]))
  if not a.baseline:print(name,repr(reader()[:280]),flush=True)
 def reader():return page.locator('#readerText').inner_text(timeout=3000)
 for _ in range(6):tap(233,233)
 tap(142,356);tap(215,320)
 for _ in range(3):tap(233,230)
 page.wait_for_timeout(350);shot('home')
 if not a.baseline:
  assert 'PIKACHU' in reader().upper(),reader()
  page.locator('#zoom').select_option('2');assert c.bounding_box()['width']==932
  page.locator('#zoom').select_option('auto')
 swipe(230,310,230,115);shot('profile')
 if not a.baseline:assert 'BOND' in reader() and 'PIKACHU' in reader(),reader()
 # Swipe down from the card or tap the card's close path, then enter settings.
 for _ in range(3):swipe(350,200,120,200)
 shot('bag')
 if not a.baseline:assert 'BAG' in reader() and 'Balls' in reader(),reader()
 swipe(230,310,230,115);swipe(230,105,230,350);shot('settings')
 if not a.baseline:
  # Network/keyboard contents must never be included in the browser reading area.
  tap(121,359);assert '沒有可顯示的文字' in reader(),reader();swipe(230,310,230,115)
  # Default is EN. The game cycles through FR DE IT PT JA KO RU TW.
  for _ in range(10):
   if re.search(r'\bTW\b',reader()):break
   tap(375,309)
  shot('settings-tw');assert re.search(r'[\u3400-\u9fff]',reader()),reader()
  page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200)
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  assert c.bounding_box()['width']<390;shot('mobile')
  page.set_viewport_size({'width':1280,'height':900})
 tap(233,362);tap(196,419);page.wait_for_timeout(4100);shot('encounter')
 tap(233,220);page.wait_for_timeout(1600);shot('battle')
 if not a.baseline:assert 'PP' in reader() and '皮卡丘' in reader() and 'Lv1' in reader(),reader()
 assert not err and not net,(err,net)
 b.close()
