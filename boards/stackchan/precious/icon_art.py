"""Original K151 pixel glyphs. Only identifiers/dimensions are read from pinned art tables.
Coordinates are on a hand-designed 20 x 20 grid; colors are encoded into the existing Art ABI.
No image assets, downloaded fonts or extra Python dependencies. See ICONS.md.
"""
import re,math
from functools import lru_cache
# ink, white, warm-white, slate, gray, silver, water/light water, purple, violet,
# fruit red, crimson, coral, orange, amber, straw, leaf, mint, forest, soil, tan, skin, pink, navy.
HEX="222739 fffffb f5ebb9 475269 838da0 cad4cf 2583ae 78deed 7b52aa c0a2d8 d53f56 952e47 fb8777 e7842f f8b938 fbe579 409858 86d976 286450 885038 bf8055 f1ba86 ec7fae 394777".split()
INK,W,CREAM,SLATE,GRAY,SILVER,BLUE,ICE,PURPLE,LILAC,RED,WINE,CORAL,ORANGE,GOLD,SUN,LEAF,MINT,FOREST,SOIL,TAN,SKIN,PINK,NAVY=range(len(HEX))
RGB=[tuple(bytes.fromhex(c)) for c in HEX]
RGB565=[((r>>3)<<11)|((g>>2)<<5)|(b>>3) for r,g,b in RGB]
V=255
class Canvas:
 def __init__(self):self.pixels=[V]*400
 def pt(self,x,y,c):
  if 0<=x<20 and 0<=y<20:self.pixels[y*20+x]=c
 def rect(self,c,x1,y1,x2,y2):
  for y in range(y1,y2+1):
   for x in range(x1,x2+1):self.pt(x,y,c)
 def ellipse(self,c,x1,y1,x2,y2):
  cx=(x1+x2)/2; cy=(y1+y2)/2;rx=(x2-x1+1)/2;ry=(y2-y1+1)/2
  for y in range(y1,y2+1):
   for x in range(x1,x2+1):
    if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1:self.pt(x,y,c)
 def line(self,c,*coords,width=1):
  for j in range(0,len(coords)-2,2):
   x,y,u,v=coords[j:j+4]; n=max(abs(u-x),abs(v-y),1)
   for i in range(n+1):
    a=round(x+(u-x)*i/n); b=round(y+(v-y)*i/n)
    self.rect(c,a,b,a+width-1,b+width-1)
 def poly(self,c,*coords):
  pts=list(zip(coords[::2],coords[1::2]));self.line(c,*coords,*coords[:2])
  for y in range(max(0,min(p[1] for p in pts)),min(20,max(p[1] for p in pts)+1)):
   cuts=[]
   for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]):
    if min(y1,y2)<=y+.5<max(y1,y2):cuts.append(x1+(y+.5-y1)*(x2-x1)/(y2-y1))
   cuts.sort()
   for a,b in zip(cuts[::2],cuts[1::2]):self.rect(c,math.ceil(a),y,math.floor(b),y)
 def outline(self):
  old=self.pixels[:]
  for i,v in enumerate(old):
   if v==V and any(0<=x<20 and 0<=y<20 and old[y*20+x]!=V for x,y in [(i%20-1,i//20),(i%20+1,i//20),(i%20,i//20-1),(i%20,i//20+1)]):self.pixels[i]=INK
 def shift(self,xoff,yoff):
  old=self.pixels[:];self.pixels=[V]*400
  for i,v in enumerate(old):self.pt(i%20+xoff,i//20+yoff,v)
HUES=[RED,BLUE,LEAF,GOLD,PURPLE,CORAL,ICE,PINK,ORANGE,NAVY,LILAC,FOREST]
def glyph(g,k,a=GOLD,b=SUN,n=0):
 p,e,r,l=g.poly,g.ellipse,g.rect,g.line
 if k=='cherries':
  l(FOREST,5,11,8,4,12,3,14,10);p(LEAF,9,3,13,1,16,2,13,4);e(WINE,1,9,10,17);e(RED,2,8,9,15);e(RED,10,10,17,17);r(CORAL,4,10,5,11);r(CORAL,12,12,13,12)
 elif k=='oran':
  e(NAVY,2,6,16,17);e(BLUE,3,6,15,16);e(ICE,5,8,8,10);p(FOREST,7,7,3,3,8,4,10,1,11,5,16,3,13,7);g.pt(W,6,8)
 elif k=='lum':
  p(FOREST,2,11,4,7,11,5,13,3,17,5,17,11,12,16,5,17,2,15);p(LEAF,3,11,6,8,12,7,15,5,16,9,13,13,8,15,4,14);l(MINT,5,12,9,10,13,8);p(MINT,11,5,8,1,12,2,14,5);l(SOIL,14,5,17,2)
 elif k=='cone':
  p(TAN,5,10,15,10,11,18,9,18);l(SOIL,7,12,12,15);l(GOLD,8,15,12,12);e(PINK,3,6,16,11);e(CREAM,5,3,14,9);p(W,7,5,10,1,11,2,11,5);l(CORAL,5,9,8,10,11,9)
 elif k in ('berry','seed','leftovers'):
  if k=='leftovers':
   p(CREAM,5,5,14,5,12,8,11,10,13,13,15,15,5,15,7,12,8,9);e(RED,4,13,15,16);l(SOIL,10,5,11,2);p(LEAF,11,4,14,2,16,3,13,5)
  elif k=='seed':
   p(a,3,14,4,10,10,5,15,4,15,9,11,15,6,17);l(b,5,14,12,7);p(LEAF,12,5,13,1,16,2,15,4)
  else:e(a,3,7,16,17);e(b,5,9,7,11);p(LEAF,5,6,6,3,10,5,12,2,11,7)
 elif k=='bottle' or k=='vial':
  upper=8 if k=='bottle' else 6
  r(SLATE,7,2,12,3);r(SILVER,8,4,11,6);p(a,7,6,12,6,15,upper+1,15,15,13,17,6,17,4,15,4,upper+2);r(CREAM,6,10,13,14)
  if n%4==0:l(a,9,10,9,14);l(a,7,12,11,12)
  elif n%4==1:l(a,7,13,9,11,12,13)
  elif n%4==2:l(a,8,11,11,14);l(a,11,11,8,14)
  else:l(a,7,12,12,12)
  l(b,6,8,8,7)
 elif k in ('gem','mega','rock','shield','badge','disk'):
  if k=='disk':
   e(a,2,4,17,16);e(b,4,5,15,14);e(INK,8,8,12,12);e(W,9,9,11,11);l(W,4,10,7,6)
  elif k=='shield' or k=='badge':
   p(a,3,4,10,2,16,4,16,10,14,14,10,17,6,14,3,10);p(b,5,5,10,4,14,5,13,10,10,13,7,10)
   if n%3==0:l(a,8,8,10,6,12,8,10,10,8,8)
   elif n%3==1:l(a,10,5,10,11);l(a,7,8,13,8)
   else:p(a,7,7,10,5,13,7,10,11)
  elif k=='rock':
   p(a,2,12,5,6,11,3,15,6,17,12,14,16,5,16);p(b,4,11,6,7,11,5,9,10);l(SLATE,10,10,14,12,12,15)
  else:
   off=n%3;p(a,2,8,5+off,4,13,3,17,7,16,11,10,17,4,12);p(b,4,8,7,5,12,5,9,10);l(W,5,8,7,6);l(INK,9,10,10,16)
   if k=='mega':l(b,7,12,10,11,13,8,15,8);l(a,8,6,11,7)
 elif k=='spark':
  p(a,9,1,11,7,17,9,12,11,10,17,8,12,2,10,7,8);p(W,9,5,10,8,13,9,10,10,9,13,8,10,5,9,8,8);g.pt(b,16,3)
 elif k=='ball' or k=='openball':
  if k=='openball':
   p(a,3,6,5,2,13,2,16,5,14,7,5,8);l(CREAM,5,6,13,4)
   p(SILVER,3,13,16,11,16,15,13,17,7,17);l(INK,4,13,15,11);e(b,8,12,10,14)
  else:
   e(SILVER,2,2,17,17);e(a,2,2,17,12);p(CREAM,3,11,16,9,15,14,12,16,7,16)
   q=7+(n%7);l(INK,3,11,15,9);e(INK,q-2,8,q+2,12);e(W,q-1,9,q+1,11);l(b,5,6,7,4,9,4)
 elif k=='bag':
  l(SOIL,7,6,7,3,12,3,12,5,width=2);p(a,4,6,7,5,13,5,16,8,16,15,14,17,5,17,3,15);p(b,5,7,14,7,13,11,7,11);r(SOIL,6,13,13,15);r(CREAM,9,10,10,12)
 elif k=='map':
  p(CREAM,2,5,7,3,12,5,17,3,17,15,12,17,7,15,2,17);l(LEAF,3,11,5,8,9,10,12,7,15,7);l(TAN,7,4,7,14);l(TAN,12,5,12,15);p(RED,10,6,12,4,14,6,12,10)
 elif k=='soap':
  e(ICE,2,8,15,16);e(BLUE,4,11,15,15);e(W,5,6,10,11);e(ICE,11,3,15,7);e(W,14,1,16,3)
 elif k=='grass':
  p(FOREST,2,16,2,6,6,11,7,3,10,10,14,2,13,11,18,5,15,16);p(LEAF,3,16,5,10,8,15,12,7,10,16);l(MINT,13,14,16,9)
 elif k=='feather':
  p(a,2,16,4,10,5,7,8,5,8,7,11,3,16,2,16,6,13,8,15,8,11,12,9,12,8,15,4,15);l(b,2,17,13,6)
 elif k=='scale':
  p(a,2,10,4,5,9,3,15,4,17,8,14,12,6,17,3,15);l(b,4,11,9,8,15,7);l(b,6,13,11,11)
 elif k=='leaf':
  p(a,2,15,3,9,7,5,15,2,17,3,15,10,11,14,5,16);l(b,3,16,13,6);l(b,7,12,7,9);l(b,10,9,13,9)
 elif k in ('drop','flame','ghost','slime'):
  if k=='flame':p(a,2,13,5,6,6,10,11,1,11,7,14,5,17,13,14,17,6,17);p(b,7,14,10,8,10,12,13,10,13,15,10,17)
  elif k=='ghost':e(a,3,3,16,15);p(a,3,9,16,8,17,17,14,15,11,17,7,15,3,17);r(INK,6,8,7,10);r(INK,12,8,13,10)
  else:p(a,3,11,10,2,16,11,16,14,12,17,7,17,3,14);l(b,6,12,8,8)
 elif k in ('bolt','claw','fang','beak'):
  if k=='bolt':p(a,9,1,16,2,11,8,16,8,5,18,8,11,4,11);l(b,10,3,7,8)
  elif k=='beak':p(a,2,12,8,5,13,5,17,8,10,10,5,15);l(b,7,10,12,7)
  else:p(a,3,3,9,5,15,2,16,6,12,12,5,17,8,11,7,7);l(b,11,7,13,5)
 elif k in ('swap','flee','arrow','down'):
  if k=='swap':p(LEAF,2,5,11,5,11,2,17,7,11,11,11,8,2,8);p(BLUE,17,12,8,12,8,9,2,14,8,18,8,15,17,15)
  elif k=='flee':p(a,4,9,8,11,12,8,14,10,12,13,17,14,17,16,5,16,2,13);l(b,2,6,7,7);l(b,1,9,4,9)
  elif k=='down':p(a,7,2,12,2,12,10,17,10,10,17,3,10,7,10)
  else:p(a,7,17,7,9,2,9,10,2,17,9,12,9,12,17)
 elif k=='heart':p(a,2,6,5,3,8,3,10,6,13,3,16,3,18,6,17,10,10,17,3,10);r(b,4,5,6,6)
 elif k=='sash':p(a,2,6,15,3,17,6,6,11,12,12,15,15,10,17,3,14,3,10,12,6,4,9);l(b,5,7,14,4)
 elif k in ('glasses','lens'):
  if k=='glasses':e(a,2,7,8,13);e(a,11,7,17,13);l(SLATE,7,8,12,8);l(b,4,9,6,8);l(b,13,9,15,8)
  else:e(a,3,2,13,12);e(ICE,5,4,11,10);l(W,6,7,8,5);l(SOIL,12,12,16,16,width=2)
 elif k=='magnet':l(a,3,4,3,11,6,14,12,14,15,11,15,4,width=3);r(SILVER,3,3,5,6);r(SILVER,15,3,17,6)
 elif k=='spoon':e(SILVER,9,2,16,9);l(SLATE,10,9,8,12,4,15,width=2);l(W,11,6,13,4)
 elif k in ('powder','sand','poop'):
  p(a,2,15,5,12,6,9,10,8,10,4,13,7,13,10,16,11,17,15,15,17,4,17);l(b,5,14,8,12,12,12)
 elif k in ('tag','book','scroll'):
  if k=='scroll':p(CREAM,4,3,16,3,14,6,13,15,3,15,5,12,6,5);l(TAN,5,4,15,4);l(a,7,8,12,8);l(a,7,11,10,11);l(TAN,3,15,13,15)
  elif k=='book':p(a,4,2,14,2,16,4,16,16,5,17,3,15,3,4);r(b,6,4,13,9);r(ICE,7,5,12,8);l(W,6,14,12,14)
  else:p(a,3,12,11,4,16,4,17,9,8,17);e(W,13,5,15,7);l(b,6,12,9,14)
 elif k=='diskette':p(a,3,3,13,3,16,6,16,16,3,16);r(SILVER,6,3,12,7);r(b,6,10,13,15);l(INK,8,12,11,12)
 elif k=='crown':p(a,2,5,6,9,10,3,13,9,17,5,15,15,4,15);l(b,5,13,14,13)
 elif k=='cord':l(SLATE,4,5,4,12,7,15,11,15,14,12,14,6,width=2);r(a,2,3,6,7);r(b,12,3,16,7)
 elif k in ('eye','bug','snow','fist','star','moon','gear','paw','wave','spiral'):
  if k=='eye':p(CREAM,1,10,6,5,11,4,17,8,18,10,12,14,7,14);e(a,7,6,12,13);r(INK,9,8,10,11)
  elif k=='bug':e(a,6,4,13,16);l(INK,9,6,9,14);l(a,5,8,2,5);l(a,5,11,2,13);l(a,14,8,17,5);l(a,14,11,17,13)
  elif k=='snow':
   for c in [(3,6,16,13),(3,13,16,6),(9,2,9,17),(6,3,9,6,12,3),(6,16,9,13,12,16)]:l(a,*c,width=2)
  elif k=='fist':p(a,3,7,5,5,7,6,8,3,10,4,12,2,14,4,16,4,17,6,14,12,12,17,6,16,6,13,2,9);l(b,5,8,7,10,10,7)
  elif k=='moon':e(a,3,2,17,16);e(V,8,0,19,11);g.pt(b,14,4)
  elif k=='gear':p(a,6,2,8,4,11,4,14,2,17,5,15,8,16,11,18,14,14,17,11,15,7,15,4,17,2,14,4,11,4,7,2,5);e(b,6,6,13,13);e(INK,8,8,11,11)
  elif k=='paw':e(a,5,9,14,16);e(b,2,6,5,10);e(b,6,2,9,7);e(b,11,2,14,7);e(b,15,6,18,9)
  elif k=='wave':p(a,1,14,5,12,9,5,13,3,17,6,13,6,11,10,12,13,17,12,16,15,10,17,5,16);l(b,5,13,10,7,13,5)
  elif k=='spiral':l(a,3,12,4,6,8,3,13,4,16,8,16,13,12,16,7,15,6,11,8,8,12,8,13,11,10,12,width=2)
  else:p(a,9,1,12,7,18,8,13,12,14,18,9,15,4,18,5,12,1,8,7,7);l(b,6,9,9,8,10,5)
 elif k=='potionplus':glyph(g,'bottle',a,b,n)
 elif k=='wrapped':
  p(a,1,6,6,8,7,5,12,5,14,8,18,6,17,13,13,12,11,15,7,14,5,12,1,14);l(b,7,9,10,6);l(b,9,12,12,9)
 elif k=='ring':e(a,2,5,16,17);e(V,5,7,13,14);p(b,9,6,12,1,17,3,17,7,13,10)
 elif k in ('hammer','pick'):
  l(SOIL,4,16,12,7,width=3);l(TAN,4,15,11,8)
  if k=='pick':p(SILVER,3,5,7,3,13,4,16,7,17,12,13,8,8,6);l(W,5,4,10,4)
  else:p(SLATE,7,3,10,1,17,8,14,12,10,9,6,6);p(SILVER,12,7,15,5,17,8,14,11)
 elif k=='ear':p(a,3,15,4,8,8,4,15,2,15,8,12,12,7,16);l(b,6,12,9,8,13,6)
 elif k=='note':l(a,7,13,7,5,15,3,15,12,width=2);l(b,8,7,14,5);e(a,2,12,8,16);e(a,10,11,16,15)
 elif k=='zzz':l(a,2,5,10,5,3,13,11,13,width=2);l(b,11,1,16,1,12,6,17,6)
 elif k=='alert':p(a,9,1,12,2,11,11,8,12,7,3);r(a,8,15,11,17)
 elif k=='anger':l(a,2,8,6,8,7,4,width=2);l(a,12,2,12,6,16,7,width=2);l(a,2,12,6,12,7,16,width=2);l(a,12,16,12,12,17,11,width=2)
 elif k=='dots':
  p(CREAM,2,5,15,5,17,7,17,12,13,14,7,14,4,17,4,14,1,12);r(SLATE,4,9,5,10);r(SLATE,8,9,9,10);r(SLATE,12,9,13,10)
 elif k=='check':l(a,2,10,7,15,16,4,width=3);l(b,4,10,7,13)
 else:raise ValueError('unknown glyph '+k)
# Alpha sprites are identified from metadata, never by reading original PNG pixels.
# ID for combat type badges is NOT the same as the FX enum.
TYPES='paw fist feather slime sand rock bug ghost gear none flame drop leaf bolt eye snow fang moon heart'.split()
EFFECTS='none paw fist feather slime sand rock bug ghost flame wave leaf bolt eye snow fang moon gear star'.split()
TYPECOL={'paw':TAN,'fist':ORANGE,'feather':ICE,'slime':PURPLE,'sand':TAN,'rock':GRAY,'bug':LEAF,'ghost':LILAC,'gear':SILVER,'flame':RED,'drop':BLUE,'wave':BLUE,'leaf':LEAF,'bolt':GOLD,'eye':PINK,'snow':ICE,'fang':PURPLE,'moon':SLATE,'heart':PINK,'star':PINK}
BALLS='POKEBALL GREATBALL ULTRABALL MASTERBALL QUICKBALL TIMERBALL DUSKBALL NETBALL NESTBALL REPEATBALL LEVELBALL FASTBALL HEAVYBALL MOONBALL DREAMBALL FRIENDBALL LUXURYBALL PREMIERBALL'.split()
BALLCOL=[(RED,CORAL),(BLUE,RED),(INK,GOLD),(PURPLE,PINK),(BLUE,GOLD),(SILVER,ORANGE),(FOREST,ORANGE),(BLUE,FOREST),(LEAF,GOLD),(ORANGE,GOLD),(RED,SUN),(ORANGE,CREAM),(SLATE,ICE),(NAVY,GOLD),(PINK,LILAC),(MINT,RED),(INK,GOLD),(CREAM,RED)]
def ball(g,i,frame=0,opened=False):
 a,b=BALLCOL[i];glyph(g,'openball' if opened else 'ball',a,b,frame)
 if i and not opened:
  # Original upper-shell markings distinguish related capture tools.
  style=i%5
  if style==0:g.line(b,6,7,8,4,10,7)
  if style==1:g.line(b,8,4,10,7,12,4)
  if style==2:g.rect(b,9,3,10,6)
  if style==3:g.line(b,4,6,8,6,11,3)
  if style==4:g.rect(b,11,5,13,7)
def portrait(g,n,role):
 # Original field-guide characters, unrelated to official trainer artwork.
 p,e,r,l=g.poly,g.ellipse,g.rect,g.line
 hue=HUES[(n+2)%len(HUES)];skin=(SKIN,TAN,SKIN,CREAM)[(n//3)%4];hair=(SOIL,INK,SLATE,ORANGE,WINE)[n%5]
 spread=(n//2)%3
 r(SLATE,6,14,8,16);r(SLATE,11,14,13,16);r(INK,5-spread,17,8,18);r(INK,11,17,14+spread,18)
 p(CREAM if role in ('oak','nurse') else hue,6,8,12,8,15,14,13,15,5,15);l(hue,9,9,10,11)
 l(skin,5,10,3 if n%2 else 4,12,1 if n%2 else 5,10 if n%2 else 14,width=2)
 l(skin,13,9,15,11,17 if n%3 else 15,8 if n%3 else 14,width=2)
 e(skin,6,2,13,8);p(hair,6,5,5,3,6,1,10,1,12,0,14,3,13,5,11,3,10,4,8,3)
 if role=='oak':l(SLATE,6,5,13,5);g.pt(W,8,5);g.pt(W,11,5);l(SLATE,10,11,10,14)
 elif role=='nurse':r(W,6,1,13,3);l(RED,9,1,9,3);r(RED,8,2,10,2)
 elif role=='girl' or n%6==1:e(hair,4,4,6,8);e(hair,13,3,15,7)
 elif role=='boy' or n%6==0:p(hue,5,3,6,1,11,1,13,3,15,3,15,4,6,4)
 elif n%6==3:r(SUN,6,2,13,3)
 g.pt(INK,8,5);g.pt(INK,11,5);g.pt(SOIL,10,7)
 if role=='chief' and n%13==12:p(GOLD,5,0,8,2,10,0,12,2,14,0,13,3,6,3)
def item(g,i):
 singles={
 1:('leftovers',RED),2:('berry',GOLD),3:('oran',BLUE),4:('lum',LEAF),5:('sash',RED),6:('mega',PURPLE),7:('sash',BLUE),8:('glasses',RED),
 9:('claw',TAN),10:('lens',GRAY),11:('rock',SILVER),12:('rock',SLATE),13:('drop',BLUE),14:('seed',LEAF),15:('magnet',RED),16:('spoon',SILVER),
 17:('snow',ICE),18:('sash',SLATE),19:('beak',GOLD),20:('fang',PURPLE),21:('sand',TAN),22:('rock',TAN),23:('powder',SILVER),24:('tag',LILAC),
 25:('fang',CREAM),26:('glasses',INK),27:('sash',CREAM),33:('gem',GOLD),34:('star',GOLD),60:('flame',RED),61:('drop',BLUE),62:('bolt',GOLD),
 63:('leaf',LEAF),64:('moon',LILAC),65:('star',ORANGE),66:('cord',BLUE),67:('crown',GOLD),68:('scale',LEAF),69:('diskette',RED),
 70:('bottle',SILVER),71:('scale',LILAC),72:('fang',CREAM),73:('scale',BLUE),74:('spark',GOLD),75:('moon',PURPLE),76:('star',PINK),
 77:('snow',ICE),78:('shield',TAN),79:('plug',GOLD),80:('bottle',RED),81:('disk',PURPLE),82:('sash',PURPLE),83:('gem',CREAM),
 84:('bag',PINK),85:('cone',CREAM),86:('rock',SLATE),87:('scroll',PURPLE),88:('scroll',BLUE),89:('map',LEAF),212:('book',RED),213:('ring',GOLD),
 228:('wrapped',BLUE),229:('bottle',PINK)}
 if i in singles:
  k,a=singles[i]
  if k=='plug':glyph(g,'bottle',GOLD,CREAM,i);g.line(SLATE,6,5,6,1,width=2);g.line(SLATE,12,5,12,1,width=2)
  else:glyph(g,k,a,CREAM if a!=CREAM else TAN,i)
 elif 28<=i<=32 or 35<=i<=44 or 50<=i<=55:
  glyph(g,'bottle' if i<41 else 'vial',HUES[(i-28)%len(HUES)],W,i)
 elif 45<=i<=49:glyph(g,['fist','shield','flee','bolt','eye'][i-45],HUES[i-45],SUN,i)
 elif 56<=i<=59:ball(g,i-56)
 elif 90<=i<=211:
  # Related stones share a motif, with 12 hues, 11 contrasting inlays and 3 facet cuts.
  j=i-90;glyph(g,'mega',HUES[j%12],HUES[(j%12+1+j//12)%12],j//12)
 elif 214<=i<=227:ball(g,i-210)
 else:raise ValueError('unmapped inventory item '+str(i))
def mine(g,name):
 p,e,r,l=g.poly,g.ellipse,g.rect,g.line
 if m:=re.fullmatch(r'MN_I(\d+)',name):
  idx=int(m[1]);ids=[33,34,22,83,11,0,60,61,62,63,63,64,64,65,75,76,74,77]
  if ids[idx]:item(g,ids[idx])
  else:glyph(g,'gem',PURPLE,ICE)
 elif m:=re.fullmatch(r'MN_F(\d+)',name):
  # Ore follows the actual collision shape of each buried iron obstacle.
  w,h,mask=[(1,4,15),(2,4,255),(4,2,255),(4,1,15),(3,3,511),(3,2,51),(3,2,58),(3,2,30),(3,2,23),(2,3,45),(2,3,30),(2,3,29),(2,3,46)][int(m[1])]
  for y in range(h):
   for x in range(w):
    if mask&(1<<(y*w+x)):
     x0=x*18//w+1;y0=y*18//h+1;x1=(x+1)*18//w;y1=(y+1)*18//h
     r(SLATE,x0,y0,x1,y1);l(GRAY,x0,y1,x0,y0,x1,y0)
 elif name in ('MN_FUNDO','MN_FAIXA') or name.startswith('MN_TERRA'):
  tone=(int(name[-1]) if name[-1].isdigit() else 0)
  a=[SOIL,TAN,SOIL,TAN,SOIL,TAN,SOIL][tone];r(a,0,0,19,19)
  if name=='MN_FAIXA':l(GOLD,0,4,19,4);l(TAN,0,16,19,16);l(SLATE,3,12,6,7);l(SLATE,12,12,15,7)
  else:
   for j in range(4+tone):
    x=(j*7+tone*3)%18;y=(j*9+tone)%18;l(TAN if a==SOIL else SOIL,x,y,x+2,y)
   if tone:l(SLATE,0,4+tone,5,6+tone,8,4+tone)
 elif name.startswith('MN_RACHA'):
  # Crack segments are transparent overlays on the existing meter.
  n=int(name[-1]);l(INK,0,3,4,6,7,5,11,12,15,9,19,12)
  if n:l(SOIL,7,5,9,1);l(SOIL,12,12,11,15,14,18)
 elif name.startswith('MN_FERRAM'):glyph(g,'pick' if name[-2]=='0' else 'hammer');g.shift(-int(name[-1]),int(name[-1]))
 elif name.startswith('MN_FAISCA'):glyph(g,'spark',[ICE,GOLD,RED][int(name[-1])],W)
 else:raise ValueError('unknown mining record '+name)
@lru_cache(maxsize=1024)
def render(name):
 g=Canvas()
 if name.startswith('MN_'):mine(g,name)
 elif m:=re.fullmatch(r'ART_IT(\d+)',name):item(g,int(m[1]))
 elif m:=re.fullmatch(r'ART_L(\d+)_(\d+)',name):portrait(g,int(m[1])*13+int(m[2]),'chief')
 elif m:=re.fullmatch(r'ART_T(\d+)',name):portrait(g,7*int(m[1])+4,'trainer')
 elif name in ('ART_OAK','ART_OAKMINI','ART_NURSE','ART_BOY','ART_GIRL'):
  role=name.split('_')[1].lower().replace('oakmini','oak');portrait(g,{'oak':4,'nurse':7,'boy':6,'girl':8}[role],role)
 elif name=='ART_EGG' or name.startswith('ART_CRACK'):
  g.poly(CREAM,3,13,4,8,7,3,10,1,13,3,16,8,17,13,15,16,12,18,7,18,4,16);g.ellipse(LEAF,5,10,8,13);g.ellipse(MINT,11,5,13,7)
  if name!='ART_EGG':
   t=int(name[-1])+1;g.line(SLATE,*[3,11,6,12,8,9,10,11,12,9,16,11][:2*(t+1)])
 elif m:=re.fullmatch(r'ART_BALL_(\w+)_(\d+)',name):ball(g,BALLS.index(m[1]),int(m[2]))
 elif m:=re.fullmatch(r'ART_BALLOPEN_(\w+)',name):ball(g,BALLS.index(m[1]),opened=True)
 elif m:=re.fullmatch(r'ART_TY(\d+)',name):
  k=TYPES[int(m[1])];glyph(g,k,TYPECOL[k],W)
 elif m:=re.fullmatch(r'ART_(FX|FS)(\d+)_(\d+)',name):
  i,t=int(m[2]),int(m[3]);k=EFFECTS[i] if m[1]=='FX' else ['arrow','down','heart','shield','spark'][i]
  glyph(g,k,TYPECOL.get(k,[LEAF,RED,PINK,BLUE,GOLD][i%5]),CREAM,t)
  g.shift([0,1,0,-1][t%4],-t%3-1)
  for j in range(t%3+1):g.pt(ICE if j%2 else GOLD,2+(j*7+t*3)%16,2+(j*5+t)%14)
 elif m:=re.fullmatch(r'ART_BADGE_([KJ])(\d+)',name):
  j=int(m[2])+(8 if m[1]=='J' else 0);glyph(g,'badge',HUES[j%12],CREAM,j)
 elif m:=re.fullmatch(r'ART_(SPARK|EXCLAMA)(\d+)',name):
  t=int(m[2]);glyph(g,'spark' if m[1]=='SPARK' else 'alert',SUN if m[1]=='SPARK' else RED,W,t);g.shift(t%3-1,-(t%2))
 else:
  mapping={
  'UI_BALL':('ball',RED),'UI_FOOD':('oran',BLUE),'UI_BATH':('soap',BLUE),'FEED_RED':('cherries',RED),'FEED_GREEN':('lum',LEAF),'FEED_CANDY':('cone',PINK),
  'MEGA':('ring',PURPLE),'MEGA_BIG':('ring',PURPLE),'SHINY':('spark',SUN),'SHINY_S':('spark',SUN),'ZZZ':('zzz',BLUE),'RAIVA':('anger',RED),
  'FOME':('leftovers',RED),'SUJEIRA':('slime',SOIL),'NOTA':('note',BLUE),'PONTOS':('dots',SLATE),'PRONTO':('check',LEAF),'CORACAO':('heart',RED),
  'HIERBA':('grass',LEAF),'POOP':('poop',SOIL),'BAG':('bag',ORANGE),'SWAP':('swap',LEAF),'FLEE':('flee',TAN),'MAP':('map',FOREST)}
  key=name.removeprefix('ART_')
  if key not in mapping:raise ValueError('unrecognized art record '+name)
  k,a=mapping[key];glyph(g,k,a,CREAM)
 g.outline();return g
def rle(g,w,h):
 data=[]
 for y in range(h):
  for x in range(w):
   v=g.pixels[min(19,(2*y+1)*10//h)*20+min(19,(2*x+1)*10//w)]
   if data and v==data[-1] and data[-2]<255:data[-2]+=1
   else:data.extend((1,v))
 if len(data)>65535:raise ValueError('Art.rleLen overflow')
 return bytes(data)
def portable_icons(s):
 """Drop source RGB/RLE data; preserve every reference, nominal extent and frame sequence."""
 s=re.sub(r'static const uint(?:16|8)_t (?:ART|MN)_\w+_(?:RLE|PAL)\[\]\s*=\s*\{[^}]*\};','',s)
 seen={};prefix='MN' if 'MN_FUNDO' in s else 'ART'
 def record(m):
  name=m[1];w=int(m[2]);h=int(m[3]);packed=rle(render(name),w,h)
  if packed in seen:sym=seen[packed];decl=''
  else:
   sym=name+'_D';seen[packed]=sym;decl='static const uint8_t '+sym+'[]={'+','.join(map(str,packed))+'};\n'
  return decl+'static const Art '+name+'={'+f'{w},{h},{prefix}_INKS,{sym},sizeof({sym})'+'};'
 s=re.sub(r'static const Art (\w+)\s*=\s*\{\s*(\d+)\s*,\s*(\d+)\s*,[^}]+\};',record,s)
 s=s.replace('#include <stdint.h>','#include <stdint.h>\nstatic const uint16_t '+prefix+'_INKS[]={'+','.join(map(str,RGB565))+'};',1)
 if not seen or (prefix+'_INKS[]=') not in s:raise ValueError('unsupported art table')
 return s

