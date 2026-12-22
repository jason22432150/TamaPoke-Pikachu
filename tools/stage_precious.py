#!/usr/bin/env python3
"""Make a *separate*, pinned K151 sketch. Never upload or change the source checkout."""
import argparse, re, shutil, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PORT=ROOT/'boards/stackchan/precious'
PIN='9424e319a36f1b2130272e00dd653dc938b72804'
def git(p,*argv):
    return subprocess.check_output(['git','-C',str(p),*argv])
def cut(s,l,r,new):
    if s.count(l)!=1 or r not in s[s.index(l)+1:]: raise ValueError('upstream boundary changed: '+l)
    a=s.index(l); return s[:a]+new+s[s.index(r,a+len(l)):]
def transition(s, signature, new):
    """Substitute one entire routine delimited by a closing brace in column zero."""
    p=s.index(signature)
    return s[:p]+new+s[s.index('\n}',p)+2:]
def portable_icons(s):
    """Retain record shapes, item map, frame selectors; generate entirely new glyphs."""
    s=re.sub(r'static const uint(?:16|8)_t (?:ART|MN)_\w+_(?:RLE|PAL)\[\]\s*=\s*\{[^}]*\};','',s)
    def glyph(m):
        name,w,h=m.group(1),int(m.group(2)),int(m.group(3))
        # Unique palette and pip count per item; opaque framed tile is visible on any ground.
        k=sum((i+7)*ord(c) for i,c in enumerate(name))
        col=0x2104|((k*13)&0xbdb7); data=[];last=-1
        for y in range(h):
            for x in range(w):
                v=255 if x in (0,w-1) or y in (0,h-1) else 0 if x in (1,w-2) or y in (1,h-2) else 2 if ((x*8//w) in (2,4,6) and (y*8//h) in (3,4) and (x*8//w)//2<=1+k%3) else 1
                if name in {'ART_OAK','ART_GIRL','ART_BOY'}:
                    u=x*30//w;z=y*42//h
                    # Original flat-paper portrait: face, fringe/hat, collar, hands and boots.
                    face=((u-15)/7)**2+((z-11)/7)**2<=1
                    v=255
                    if 32<=z<=39 and (7<=u<=13 or 17<=u<=23):v=0
                    if 38<=z<41 and (4<=u<=13 or 17<=u<=25):v=0
                    if 17<=z<=33 and abs(u-15)<=6+(z-16)//4:v=2 if name=='ART_OAK' else 1
                    if 21<=z<=30 and abs(u-15) in (9,10,11):v=1 if z<28 else 2
                    if face:v=2
                    if 5<=z<=9 and abs(u-15)<=(z-3)*2:v=0
                    if name=='ART_BOY' and 6<=z<=8 and 6<=u<=23:v=1
                    if name=='ART_GIRL' and 9<=z<=17 and u in (7,8,22,23):v=0
                    if z==11 and u in (12,18):v=0
                    if z==14 and 14<=u<=16:v=0
                    if 17<=z<=21 and abs(u-15)<=21-z:v=1 if name=='ART_OAK' else 2
                    if name=='ART_OAK' and 22<=z<=31 and u==15:v=0
                elif name=='ART_EGG' or name.startswith('ART_CRACK'):
                    u=x/w;z=y/h; inside=((u-.5)/(.27+.15*z))**2+((z-.52)/.47)**2
                    v=255 if inside>1 else 0 if inside>.87 else 2
                    if v==2 and ((u-.36)**2+(z-.47)**2<.005 or (u-.63)**2+(z-.75)**2<.004):v=1
                    if v!=255 and name!='ART_EGG' and .25<=u<.33+.11*int(name[-1]) and abs(z-(.4+abs((u*5)%1-.5)*.25))<.025:v=0
                if v==last and data[-2]<255:data[-2]+=1
                else:data.extend((1,v));last=v
        return 'static const uint16_t '+name+'_P[]={0x1082,'+str(col)+',0xffff};\nstatic const uint8_t '+name+'_D[]={'+','.join(map(str,data))+'};\nstatic const Art '+name+'={'+f'{w},{h},{name}_P,{name}_D,sizeof({name}_D)'+'};'
    return re.sub(r'static const Art (\w+)\s*=\s*\{\s*(\d+)\s*,\s*(\d+)\s*,[^}]+\};',glyph,s)
def stage(up,out,relay):
    if git(up,'rev-parse','HEAD').decode().strip()!=PIN:raise ValueError('wrong Precious Edition revision')
    if out.exists():raise ValueError('choose a new, empty output path')
    if relay and not re.fullmatch(r'(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[A-Za-z]{2,63}',relay): raise ValueError('relay must be a DNS name, without scheme, port or path')
    out.mkdir(parents=True)
    for raw in git(up,'ls-tree','--name-only','-z',PIN).decode().split('\0'):
        if not raw or Path(raw).suffix not in {'.ino','.cpp','.h'} or raw in {'atualiza.cpp','usbdisco.cpp','sha256.cpp','rtcbat.cpp','imu.cpp','pin_config.h'}:continue
        # Use committed blobs, never untrusted working-tree overrides or symlinks.
        s=git(up,'show',PIN+':'+raw).decode('utf-8-sig').replace('\r\n','\n')
        if raw=='TamaPoke.ino':
            s=s.replace('#include "TouchDrvCSTXXX.hpp"','#include "precious_board.h"').replace('#define FW_VERSION "1.63"','#define FW_VERSION "1.63-K151"')
            s=cut(s,'Arduino_DataBus *bus =','// fuente CJK','static PreciousCanvas preciousCanvas;\nstatic PreciousCanvas *gfx=&preciousCanvas;\nstatic PreciousPanel preciousPanel;\nstatic PreciousPanel *panel=&preciousPanel;\nstatic bool preciousReady=false;\n')
            s=cut(s,'  loadLang();','  // LA TARJETA','  if (!preciousBoardStart(*gfx)) return;\n  loadLang();\n  applyLangFont();\n')
            s=s.replace('  audioBegin();','  preciousReady = true;\n  audioBegin();',1)
            s=s.replace('void loop() {','void loop() {\n  if (!preciousReady) { delay(100); return; }\n  preciousBoardUpdate();')
            s=cut(s,'  if (!gTouchIrq && !wasPressed) return;','  // gimnasio:', '  auto pt=preciousTouch();\n  int16_t x=pt.x,y=pt.y; bool pressed=pt.valid;\n')
            s=transition(s,'void handleSerial() {','void handleSerial() {}') # no raw SD upload / reset / WiFi commands
            s=s.replace('  return (int16_t)regionAt(pet.region).starters[i < 3 ? i : 0];','  if (i==3 && pet.region==0) return 25;\n  return (int16_t)regionAt(pet.region).starters[i < 3 ? i : 0];')
            s=s.replace('#define STARTER_DEX_COUNT 3','#define STARTER_DEX_COUNT (pet.region==0 ? 4 : 3)').replace('#define STARTER_ROW_Y 110','#define STARTER_ROW_Y 87').replace('#define STARTER_ROW_H 70','#define STARTER_ROW_H 61')
            s=s.replace('for (int i = 0; i < 3; i++) {\n      int ry = STARTER_ROW_Y','for (int i = 0; i < STARTER_DEX_COUNT; i++) {\n      int ry = STARTER_ROW_Y').replace('for (int i = 0; i < 3; i++) {\n    int16_t d = starterDex','for (int i = 0; i < STARTER_DEX_COUNT; i++) {\n    int16_t d = starterDex')
        if raw=='TamaPoke.ino':
            s=transition(s,'static const char *dexDesc(int16_t dex) {','''static const char *dexDesc(int16_t dex) {
  if (dex < 1 || dex > DEX_COUNT) return "";
  static char label[128]; const auto& e=DEX_TBL[dex];
  snprintf(label,sizeof(label),"#%04u %s | HP %u / Atk %u / Def %u / SpA %u / SpD %u / Spe %u",
    (unsigned)dex,dexName(dex),e.bHp,e.bAtk,e.bDef,e.bSpA,e.bSpD,e.bSpe);
  return label;
}''')
        if raw=='audio.cpp':
            s=s.replace('#include <ESP_I2S.h>','#include <M5Unified.h>').replace('#include <SD_MMC.h>','#include <SD.h>\n#define SD_MMC SD').replace('#include <Preferences.h>','#include "pe_prefs.h"').replace('Preferences p;', 'PePrefs p;').replace('begin("tamapoke",','begin("pe-k151",')
            s=s.replace('static I2SClass i2s;','')
            s=cut(s,'static void updateAmplifierPower()', '// ---- sintetizador',"""static uint8_t gVol=AUDIO_VOL_MAX;
static void applyVolume(){const uint8_t levels[]={0,16,32,64}; M5.Speaker.setVolume(levels[gVol>AUDIO_VOL_MAX?0:gVol]);}
static void updateAmplifierPower(){if(!gOn || gSleeping)M5.Speaker.stop(0);}
""")
            s=cut(s,'  // I2S primero:', '  PePrefs p;', '  if(!M5.Speaker.isEnabled())return;\n')
            # Speaker consumes asynchronously. Do not mutate a playing buffer.
            s=s.replace('    i2s.write((uint8_t *)buf, BLOQUE * 4);','    if(M5.Speaker.playRaw(buf,BLOQUE*2,SAMPLE_RATE,true,1,0,true)) while(M5.Speaker.isPlaying(0)) vTaskDelay(1);')
            s=s.replace('  xTaskCreatePinnedToCore(audioTask,', '  if(!gQ || !gMix){gReady=false;return;}\n  xTaskCreatePinnedToCore(audioTask,')
        if raw=='pet.cpp':
            s=s.replace('#include <SD_MMC.h>','#include <SD.h>\n#define SD_MMC SD')
            for a,b in (('"/save','"/pe/save'),('"/boxes','"/pe/boxes'),('"/troca','"/pe/troca')):s=s.replace(a,b)
            s=s.replace('prefs.begin("tamapoke", false);','prefs.begin("pe-k151", false);')
        if raw in {'pet.h','i18n.cpp','TamaPoke.ino'}:
            s=s.replace('#include <Preferences.h>','#include "pe_prefs.h"').replace('Preferences ', 'PePrefs ').replace('begin("tamapoke",','begin("pe-k151",')
        if raw=='sdmon.cpp':
            s=s.replace('#include <SD_MMC.h>','#include <SD.h>\n#include "embedded_mon.h"\n#include "pe_creature.h"\n#define SD_MMC SD')
            s=transition(s,'bool sdBegin() {','bool sdBegin() { sdReady=SD.cardType()!=CARD_NONE; return sdReady; }')
            s=transition(s,'bool sdSerialCommand(const String &line) {','bool sdSerialCommand(const String &) {return false;}')
            s=s.replace('  if (!sdUsable()) return false;\n  if (extra < 0', '  if (extra < 0')
            s=cut(s,'  if (!f) return false;\n\n  uint32_t size = f.size();','  uint8_t nActs = blob[4];','''  uint32_t size=f?f.size():0; const uint8_t *data=nullptr;
  if (!f && !rota && extra<0 && (dexNum==25 || dexNum==26)) data=embeddedMonData(dexNum,shiny,size);
  bool generic=!f && !data && !rota && (pref=='p' || pref=='m' || pref=='v');
  if(generic)size=peCreature::Bytes;
  if (size<7 || size>3UL*1024*1024 || (!f && !data && !generic)) return false;
  blob=(uint8_t*)ps_malloc(size); if(!blob)return false;
  if(generic){unsigned id=extra<0?(unsigned)dexNum:1026U+(unsigned)extra+(pref=='m'?512U:0U);
    if(!peCreature::draw(blob,size,id,shiny)){unload();return false;}}
  else if(data)memcpy(blob,data,size); else if(f.read(blob,size)!=size){unload();return false;}
  f.close(); if(memcmp(blob,"TPK2",4)){unload();return false;}
''')
            s=s.replace('if (!loaded || dex < 1 || dex > count) return nullptr;',
                        'if(dex<1||dex>1025)return nullptr; if(!loaded || dex>count)return peCreature::thumb(dex);')
        if raw in {'art.h','mina_art.h'}:s=portable_icons(s)
        if raw in {'dex_text.h','dex_text_l.h'}:
            # Original compact factual dex entries, rather than distributing official flavour text.
            s="#pragma once\n// K151 uses a generated, localized factual stat card.\n"
        if raw=='troca_radio.h':s=re.sub(r'(#define RADIO_SERVIDOR )"[^"]+"',lambda m:m.group(1)+'"'+relay+'"',s)
        if raw=='troca_radio.cpp':s=s.replace('if (!radioCodigoOk(codigo)) return false;','if (!RADIO_SERVIDOR[0] || !radioCodigoOk(codigo)) return false;')
        if raw=='rede.cpp':s=s.replace('begin("rede",','begin("pe-k151-net",')
        if raw=='rede_ui.ino':
            s=transition(s,'void renderRedeAtualiza() {','''void renderRedeAtualiza() {
  redeLinha("K151: local USB only", 144, 2, CARD_INK);
  redeLinha("Wireless updates disabled", 200, 2, CARD_SOFT);
  redeBotao(RD_OK_X,RD_OK_Y,RD_OK_W,RD_OK_H,UI_WHITE,UI_INK,"<");
}''')
        (out/raw).write_text(s,encoding='utf8')
    import sys
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(PORT)); from locale_port import update as update_locale
    update_locale(ROOT,out)
    hal=ROOT/'boards/stackchan/hal'
    for name in ['board_hal.h','stackchan_hal.h','efuse_policy.h','nvs_guard.cpp','nvs_guard.h','boot_trace.h','boot_trace.cpp']:shutil.copy(hal/name,out)
    for name in ['embedded_mon.cpp','embedded_mon.h','batcurve.h']:shutil.copy(ROOT/'TamaPoke'/name,out)
    rtc=(ROOT/'TamaPoke/rtcbat.cpp').read_text().split('#if BOARD_STACKCHAN\n',1)[1].split('\n#else',1)[0]
    (out/'rtcbat.cpp').write_text(rtc+'\nvoid pwrChargeSetup(){}\nvoid pwrChargeReport(){}\nbool pwrKeyHeld(){return M5.BtnPWR.isPressed();}\nvoid pwrOff(){batPowerOff();}\n')
    for p in PORT.glob('*'):
        if p.suffix in {'.cpp','.h'}:shutil.copy(p,out)
    shutil.copy(ROOT/'boards/stackchan/partitions.csv',out)
    for name in ['LICENSE','CREDITS.md']:(out/('PRECIOUS-'+name)).write_bytes(git(up,'show',PIN+':'+name))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('source',type=Path);a.add_argument('out',type=Path);a.add_argument('--relay',default='');v=a.parse_args()
    stage(v.source,v.out,v.relay)
