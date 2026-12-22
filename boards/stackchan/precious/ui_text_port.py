"""K151-only typography; change positions/ink in existing rows, never game or touch logic."""
def once(s,old,new):
    if s.count(old)!=1: raise ValueError('text port: unexpected pinned source: '+old[:72])
    return s.replace(old,new)
def apply(out):
    p=out/'TamaPoke.ino';s=p.read_text()
    s=once(s,'#define CARD_SOFT  C565(0x76, 0x8c, 0x94)','#define CARD_SOFT  C565(0xab, 0xc2, 0xcc)')
    # Measure the requested scale rather than whichever label was painted last.
    s=once(s,'  gfx->getTextBounds(s, 0, 0, &x1, &y1, &w, &h);\n  return w;',
        '  const uint8_t before=gTextSize;\n  gfx->setTextSize(size>=CJK_SIZE_DIV?size/CJK_SIZE_DIV:1);\n  gfx->getTextBounds(s, 0, 0, &x1, &y1, &w, &h);\n  gfx->setTextSize(before); return w;')
    s=s.replace('textW(s, gTextSize)','textW(s, gCjkFont ? gTextSize*CJK_SIZE_DIV : gTextSize)').replace('textW(buf, gTextSize)','textW(buf, gCjkFont ? gTextSize*CJK_SIZE_DIV : gTextSize)')
    start=s.index('void drawHeader(const char *name, uint16_t nameColor, const char *msg, bool shiny) {')
    end=s.index('\n}',start)+2
    s=s[:start]+'''void drawHeader(const char *name, uint16_t nameColor, const char *msg, bool shiny) {
  drawBattery();
  const int reserve=shiny?ART_SHINY.w+7:0;
  // 2x-thick stable reading surface instead of a colour-on-scenery glyph with four outlines.
  gfx->fillRoundRect(62,44,342,84,13,C565(0x1d,0x2d,0x39));
  gfx->fillRoundRect(73,53,5,61,2,nameColor);
  uint8_t ts=tallaQueCabe(name,56,3,reserve);
  while(ts>1 && textW(name,ts)+reserve>294) --ts;
  uint16_t nw=textW(name,ts);int x=CX-(int(nw)+reserve)/2;
  if(shiny)drawShinyStar(ART_SHINY,x+ART_SHINY.w/2,76);
  gfx->setTextColor(C565(0xfb,0xfb,0xf3));setSize(ts);setCur(x+reserve,55);printT(name);
  uint8_t ms=tallaQueCabe(msg,94,3,0);
  while(ms>1 && textW(msg,ms)>300)--ms;
  gfx->setTextColor(C565(0xcc,0xee,0xe4));setSize(ms);setCur(centerX(msg,ms),94);printT(msg);
}'''+s[end:]
    s=once(s,'''    setSize(1);
    setCur(360 - (int)strlen(der) * LATIN_ADV, y + 12);
    printT(der);''','''    uint8_t qtySize=textW(der,2)<=54?2:1;
    setSize(qtySize);
    setCur(368-(int)textW(der,qtySize),y+(qtySize==2?8:12));
    printT(der);''')
    p.write_text(s)
    p=out/'battle_ui.ino';s=p.read_text()
    start=s.index('  gfx->setCursor(nx, y + 5);',s.index('static void btHpBar('))
    end=s.index('  gfx->fillRect(x + 8, y + 18',start)
    s=s[:start]+'''  const char *nm=c.isMega()?MEGA_TBL[c.megaIdx].name:dexNameForm(c.pareceDex(),c.pareceForm());
  char lv[14];snprintf(lv,sizeof(lv),"%s%u",sigla("Lv"),(unsigned)c.level);
  // Give every part its own measured column: name, rotating status when present, then level.
  bool chip=c.status!=0 || c.confuseTurns;
  for(uint8_t i=0;i<SG_COUNT;i++)if(c.stage[i])chip=true;
  int lvx=x+w-6-int(textW(lv,2));
  int maxName=(chip?x+w-80:lvx)-nx-4;
  if(maxName>0)printNaLargura(nm,nx,y+1,maxName,2);
  setSize(2);setCur(lvx,y+1);printT(lv);
'''+s[end:]
    # Correct upstream assumption that the chip is always before a 6px-advance level.
    s=once(s,'  btStatusChip(x + w - 78, y + 3, c);','  if(chip)btStatusChip(lvx-36,y+2,c);')
    s=once(s,'  int maxName=(chip?x+w-80:lvx)-nx-4;','  int maxName=lvx-(chip?38:0)-nx-4;')
    # Battle move power / PP each has a fixed separate column; reserve 48px for the arrows.
    s=once(s,'  gfx->setCursor(233 - 62, BT_CARD_Y0 + 60);\n  printCru(izq);',
       '  printNaLargura(izq, x0+32, BT_CARD_Y0+58, w/2-38, 2);')
    s=once(s,'  gfx->setCursor(233 + 58 - (int)strlen(der) * 3, BT_CARD_Y0 + 60);\n  gfx->print(der);',
       '  uint8_t ppSize=textW(der,2)<=w/2-38?2:1; setSize(ppSize);\n  setCur(x0+w-32-textW(der,ppSize),BT_CARD_Y0+58+(ppSize==1?4:0));printT(der);')
    p.write_text(s)
