"""Adapt the pinned round source at the UI/input layer, leaving game and other boards untouched."""
from ui_text_port import once
def fn(s,signature,body):
 a=s.index(signature);b=s.index('\n}',a)+2;return s[:a]+signature+'\n'+body+'\n}'+s[b:]
def apply(out):
 for path in out.glob('*.ino'):
  s=path.read_text()
  s=s.replace('gfx->fillCircle(CX, CY, 231, ', 'gfx->fillScreen(')
  if path.name=='TamaPoke.ino':
   s=fn(s,'void drawDexSkin() {', '''  gfx->fillScreen(DEX_BG);
  for(int x=0;x<LCD_WIDTH;x+=DEX_STEP) gfx->fillRect(x,0,1,LCD_HEIGHT,DEX_GRID);
  for(int y=0;y<LCD_HEIGHT;y+=DEX_STEP) gfx->fillRect(0,y,LCD_WIDTH,1,DEX_GRID);
  gfx->fillRect(0,0,LCD_WIDTH,4,DEX_TEAL);
  gfx->fillRect(0,LCD_HEIGHT-4,LCD_WIDTH,4,DEX_TEAL);''')
   s=fn(s,'int anchoUtil(int y, int alto) {','  (void)y;(void)alto;return LCD_WIDTH-16;')
   s=fn(s,'int anchoVisible(int y) {','  (void)y;return LCD_WIDTH-16;')
   a=s.index('  int alto = 8 * gTextSize;',s.index('static const char *recortaAlPanel'))
   b=s.index('  // Empezar FUERA',a)
   s=s[:a]+'  const int izq=8,der=LCD_WIDTH-8;\n'+s[b:]
   s=s.replace('int c = (int)sqrtf((float)(BAG_TAB_R * BAG_TAB_R - 161 * 161));','int c = LCD_WIDTH/2-8;')
   # Wider status card with actual 2x stroke labels and a straight bottom toolbar.
   s=s.replace('#define CHAPA_X 108','#define CHAPA_X 20').replace('#define CHAPA_W 250','#define CHAPA_W 426').replace('#define CHAPA_H 46','#define CHAPA_H 62')
   s=s.replace('  setSize(1);\n  setCur(x, y + 1);\n  printT(rotulo);','  setSize(2);\n  setCur(x,y);printT(rotulo);')
   s=s.replace('for (const char *r : R) { int w = textW(r, 1);','for (const char *r : R) { int w = textW(r, 2);')
   s=s.replace('const int passo = ferido ? 13 : 18;','const int passo = ferido ? 18 : 22;')
   a=s.index('    gfx->fillCircle(cx, cy, BTN_HALF, INK_K);',s.index('void drawButtons() {'));b=s.index('    if (!off) drawBtnIcon',a)
   s=s[:a]+'''    gfx->fillRoundRect(cx-30,cy-28,60,56,5,INK_K);
    gfx->fillRoundRect(cx-28,cy-26,56,52,4,off?UI_TRACK:UI_WHITE);
    gfx->fillRect(cx-24,cy+18,48,4,cor);
'''+s[b:]
   a=s.index('      gfx->setTextColor(C565(0x8a, 0x93, 0xb0));',s.index('printT("? ? ?");',s.index('void renderMap() {')));b=s.index('      printT(f);',a)+len('      printT(f);')
   s=s[:a]+'''      // An original, explicitly schematic route when no licensed region poster is on SD.
      gfx->fillRect(x0+4,y0+4,w-8,h-8,C565(0x25,0x47,0x4d));
      for(int k=0;k<7;k++){int px=x0+27+k*(w-54)/6;
        int py=MAP_CY-22+int((k*17+mapView*9)%50)-24;
        if(k){int last=MAP_CY-22+int(((k-1)*17+mapView*9)%50)-24;
          gfx->drawLine(px-(w-54)/6,last,px,py,UI_WHITE);}
        gfx->fillRect(px-4,py-4,9,9,k?DEX_TEAL:UI_BAR_WARN);}
      gfx->setTextColor(UI_WHITE);setSize(2);
      const char *f="REGION GUIDE";setCur(centerX(f,2),MAP_CY+35);printT(f);'''+s[b:]
   # Both paint and hit detection consume the same buttons[] entries.
   for (ox,oy),nx in zip([(74,337),(127,390),(196,419),(270,419),(339,390),(392,337)],(39,116,194,272,350,427)):
    import re
    s,n=re.subn(r'(\{\s*)'+str(ox)+r',\s*'+str(oy)+r'(, (?:SPR_ICON|nullptr))',lambda m:m[1]+str(nx)+', 419'+m[2],s,count=1)
    assert n==1
   s=s.replace('#include "precious_board.h"','#include "precious_board.h"\n#include "pe_landscape.h"')
   marker='  int16_t x=pt.x,y=pt.y; bool pressed=pt.valid;'
   s=once(s,marker,marker+'''
  // One physical pointer belongs to one surface until release; crossing the divider
  // never triggers a game action or a different shortcut.
  static uint8_t owner=0; static int railSlot=-1; static PeScene railScene=PE_DIALOG;
  if(!owner && pressed){owner=x>=GAME_SIZE?2:1;if(owner==2){
     railSlot=(!(dimStage||screenOff))?peSlot(y):-1;railScene=peScene();
     screenOff=false;lastInteract=millis();}}
  if(owner==2){if(pressed && (x<GAME_SIZE||peSlot(y)!=railSlot||peScene()!=railScene))railSlot=-1;
    if(!pressed){int hit=railSlot;owner=0;railSlot=-1;if(hit>=0&&peScene()==railScene)peAction(railScene,hit);}
    return;}
  if(owner==1 && pressed && x>=GAME_SIZE){owner=3;wasPressed=false;mimoDedo=false;}
  if(owner==3){if(!pressed)owner=0;return;}
  if(!pressed)owner=0;''')
   s += '\n#include "pe_scene_impl.h"\n'
  if path.name=='battle_ui.ino':
   s=fn(s,'static int btHalf(int y) {','  (void)y;return LCD_WIDTH/2;')
   a=s.index('    int dy = Y - R;');b=s.index('    const uint8_t *fila',a);s=s[:a]+'    int x0=0,x1=LCD_WIDTH-1;\n'+s[b:]
  if path.name=='aventura_ativ.ino':
   a=s.index('        const int y = y0 + r * 2 + k, dy = y - CY;');b=s.index('        for (uint16_t *p',a)
   s=s[:a]+'''        const int y=y0+r*2+k;
        if (y<0||y>=LCD_HEIGHT)continue;
        int xa=x0+c*2, xb=xa+t*2;
        if(xa<0)xa=0;if(xb>LCD_WIDTH)xb=LCD_WIDTH;if(xa>=xb)continue;
'''+s[b:]
  path.write_text(s)
