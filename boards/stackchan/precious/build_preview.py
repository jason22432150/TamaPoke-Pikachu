#!/usr/bin/env python3
"""Build the board port as a self-contained, network-free playable HTML."""
from pathlib import Path
import argparse,subprocess,shutil,tempfile,sys,re
ROOT=Path(__file__).resolve().parents[3]; PORT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
from host_hal import prepare,adapt
def run(*cmd,**kw):subprocess.run(list(map(str,cmd)),check=True,**kw)
p=argparse.ArgumentParser()
p.add_argument('source',type=Path);p.add_argument('font_src',type=Path);p.add_argument('font_library',type=Path)
p.add_argument('output',type=Path);p.add_argument('--native-test',action='store_true');a=p.parse_args()
up=a.source.resolve();output=a.output.resolve()
if output.exists():sys.exit('Output already exists; protect your copy')
with tempfile.TemporaryDirectory() as tmp:
    game=Path(tmp)/'TamaPoke';run(sys.executable,ROOT/'tools/stage_precious.py',up,game)
    shim=prepare(up,game);desktop=game/'desktop'
    gfx=shim/'gfx.cpp'; g=gfx.read_text()
    for before, after in [
      ('void Arduino_Canvas::fillScreen(uint16_t c) {','extern void peClearReading();\nvoid Arduino_Canvas::fillScreen(uint16_t c) {\n cierraRun();peClearReading();'),
      ('void Arduino_Canvas::cierraRun() {', 'extern void peNoteRun(int,int,const std::string&,bool);\nvoid Arduino_Canvas::cierraRun() {\n  if(!_run.empty()) peNoteRun(_runX,_runY,_run,_u8!=nullptr);'),
      ('  _frames++;\n  simOnFlush(this);','  cierraRun();\n  _frames++;\n  simOnFlush(this);')]:
        assert g.count(before)==1;g=g.replace(before,after)
    gfx.write_text(g)
    (game/'pe_text_tables.h').write_text('\n'.join('static const uint16_t '+enc+'[128]={'+','.join(str(ord(bytes([i]).decode(enc))) for i in range(128,256))+'};' for enc in ['cp437','cp866']))
    shutil.copytree(up/'desktop/tools',desktop/'tools')
    run(sys.executable,ROOT/'tools/generate_zh_tw_font.py','--u8g2',a.font_src.resolve(),'--out',game/'tpk_zh_tw_font.h')
    # Literal bytes of the exact two fonts the native version renders.
    f=(a.font_library/'src/clib/u8g2_fonts.c').read_text(encoding='latin-1')
    fonts=[]
    for name in ['u8g2_font_unifont_t_japanese3','u8g2_font_unifont_t_korean2']:
        m=re.search('const uint8_t '+name+r'\[\d+\] U8G2_FONT_SECTION\([^)]*\) =\s*(.*?);\s*\n',f,re.S)
        if not m:sys.exit('Missing pinned font '+name)
        fonts.append('const uint8_t '+name+'[]='+m[1]+';')
    (shim/'u8g2_cjk_dados.inc').write_text('\n'.join(fonts))
    # Only hardware I/O, not the game's renderer, simulation or saves, is replaced.
    (game/'precious_board.h').write_text("""#pragma once
#include "Arduino_GFX_Library.h"
#include "TouchDrvCSTXXX.hpp"
#include "board_hal.h"
#include "pe_prefs.h"
#include "SD.h"
class PreciousCanvas:public Arduino_Canvas {public:PreciousCanvas():Arduino_Canvas(466,466,nullptr){}};
struct PreciousPanel{void setBrightness(uint8_t){}};
inline bool preciousBoardStart(PreciousCanvas& c){return c.begin() && SD.exists("/pe/ENABLE.TXT") && peOpenStore();}
inline void preciousBoardUpdate(){}
inline LogicalPoint preciousTouch(){static TouchDrvCST92xx t; int16_t x=0,y=0;bool down=t.getPoint(&x,&y,1);return {x,y,down};}
""")
    noflash=game/'no_wireless_flash.cpp';noflash.write_text(noflash.read_text().split('bool usbMscBegin()',1)[0])
    run(sys.executable,desktop/'tools/gen_sketch.py')
    sources=[desktop/'build/sketch.cpp',shim/'shim.cpp',shim/'fs.cpp',shim/'gfx.cpp']+[game/(s+'.cpp') for s in ('pet','i18n','sdmon','gestos','mimos','mina','battle','troca','troca_radio','rede','no_wireless_flash','duelo','pvp','dupla','pe_prefs','embedded_mon')]
    flags=['-std=c++17','-O1','-I',shim,'-I',game,'-DU8G2_FONT_SECTION(x)=','-Wno-enum-compare']
    if a.native_test:
        run('c++',*flags,*sources,'-x','c++',PORT/'web_bridge.cpp.in','-o',output)
    else:
        run('em++',*flags,*sources,'-x','c++',PORT/'web_bridge.cpp.in','-lidbfs.js','-sALLOW_MEMORY_GROWTH','-sINITIAL_MEMORY=67108864','-sSINGLE_FILE','-sFORCE_FILESYSTEM','-sENVIRONMENT=web','-sMODULARIZE','-sEXPORT_NAME=TamaModule','-sEXPORTED_FUNCTIONS=["_pe_init","_pe_tick","_pe_input","_pe_frame","_pe_save","_pe_reading","_pe_reading_version"]','-sEXPORTED_RUNTIME_METHODS=["FS","IDBFS","HEAPU16","UTF8ToString"]','-o',desktop/'web.js')
        script=(desktop/'web.js').read_text()
        output.write_text((PORT/'preview.html.in').read_text().replace('/*WASM_MODULE*/',script.replace('</script','<\\/script')))
