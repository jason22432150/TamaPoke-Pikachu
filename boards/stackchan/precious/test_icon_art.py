"""Verify every original sprite is covered and meaningful at K151 scale."""
from pathlib import Path
import sys,re,unittest
import icon_art as art
class Icons(unittest.TestCase):
 def test_scope(self):
  path=Path(sys.argv_up)
  names=[]
  for fn in ('art.h','mina_art.h'):
   source=(path/fn).read_text()
   for name,w,h in re.findall(r'static const Art (\w+)\s*=\s*\{\s*(\d+)\s*,\s*(\d+)',source):
    g=art.render(name); self.assertTrue(g and g.pixels,name);names.append(name)
    w=int(w);h=int(h);pairs=art.rle(g,w,h)
    self.assertEqual(sum(pairs[::2]),w*h,name)
    self.assertLessEqual(max(pairs[::2]),255,name);self.assertGreater(len(set(pairs[1::2])),1,name)
  self.assertGreater(len(names),600)
  with self.assertRaises(ValueError):art.render('ART_NEW_UNKNOWN')
 def test_food(self):
  gs=[art.render(n) for n in ['ART_FEED_RED','ART_UI_FOOD','ART_FEED_GREEN','ART_FEED_CANDY']]
  masks=[tuple(v!=255 for v in g.pixels) for g in gs];self.assertEqual(len(set(masks)),4)
  for g in gs:
   density=sum(c!=255 for c in g.pixels)/len(g.pixels);self.assertTrue(.2<density<.85)
   self.assertGreaterEqual(len(set(g.pixels)) - 1,5)
 def test_semantics(self):
  for group in [('ART_BAG','ART_MAP','ART_SWAP','ART_FLEE','ART_HIERBA'),('ART_UI_BATH','ART_UI_FOOD','ART_UI_BALL'),('MN_FERRAM00','MN_FERRAM10'),('ART_TY2','ART_TY10','ART_TY12','ART_TY5')]:
   masks=[tuple(v!=255 for v in art.render(n).pixels) for n in group]
   self.assertEqual(len(masks),len(set(masks)),group)
  for key in ('ART_BALL_GREATBALL','ART_FX3','ART_FS2'):
   self.assertNotEqual(art.render(key+'_0').pixels,art.render(key+'_1').pixels,key)
if __name__=='__main__':
 sys.argv_up=sys.argv.pop(1);unittest.main()
