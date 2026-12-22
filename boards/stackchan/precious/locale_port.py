"""Combine the existing K151 Traditional Chinese strings with the pinned Precious IDs.
Never index nine-language source arrays with the appended language ID.
"""
import re
def update(root,out):
    legacy=root/'TamaPoke'
    def read(f): return (out/f).read_text()
    def write(f,s): (out/f).write_text(s)
    ids=lambda s: re.findall(r'\bS_[A-Z0-9_]+\b',re.sub(r'//[^\n]*','',s.split('enum StrId',1)[1].split('STR_COUNT',1)[0]))
    oldids=ids((legacy/'i18n.h').read_text())
    z=(legacy/'i18n.cpp').read_text().split('// ZH_TW_FONT_BEGIN',1)[1].split('// ZH_TW_FONT_END',1)[0]
    strings=re.findall(r'"[^"\n]*"',z)
    if len(strings)!=len(oldids):raise ValueError('legacy locale mismatch')
    h=read('i18n.h');newids=set(ids(h))
    h=h.replace('LANG_KO, LANG_RU, LANG_COUNT','LANG_KO, LANG_RU, LANG_ZH_TW, LANG_COUNT').replace('((l) == LANG_JA || (l) == LANG_KO)','((l) == LANG_JA || (l) == LANG_KO || (l)==LANG_ZH_TW)')
    write('i18n.h',h)
    # Preserve terms with no format arguments; formatted strings keep upstream
    # arity by falling back to English except the known, explicitly typed cases.
    table={i:s for i,s in zip(oldids,strings) if i in newids and '%' not in s}
    table.update(S_POKEDEX_FMT='"圖鑑 %u/%u"',S_NAME_FMT='"%s%s Lv.%u"',S_RELEASE_FMT='"放生%s？"')
    cases='\n'.join('case '+i+': return '+s+';' for i,s in table.items())
    s=read('i18n.cpp').replace('return STRINGS[gLang][id];','''if (gLang==LANG_ZH_TW){switch(id){
'''+cases+'''
default:return STRINGS[LANG_EN][id];}}
return STRINGS[gLang][id];''')
    for name in ['MED_NAME','MED_LBL','MED_DSC']:s=s.replace(name+'[gLang]',name+'[gLang==LANG_ZH_TW?LANG_EN:gLang]')
    write('i18n.cpp',s)
    d=read('dex.h').replace('const uint8_t l = gLang < LANG_COUNT','const uint8_t l = gLang < LANG_ZH_TW')
    names=(legacy/'dex.h').read_text().split('// ZH_TW_FONT_BEGIN',1)[1].split('// ZH_TW_FONT_END',1)[0].replace('DEX_COUNT + 1','152')
    fn='static inline const char *dexName(int16_t dex) {'
    d=d.replace(fn,names+'\n'+fn+'\n  if(gLang==LANG_ZH_TW && dex>=1 && dex<=151)return DEX_NAME_ZH_TW[dex];')
    write('dex.h',d)
    s=read('TamaPoke.ino').replace('#include <U8g2lib.h>','#include <U8g2lib.h>\n#include "tpk_zh_tw_font.h"')
    s=s.replace('gfx->setFont((gLang == LANG_KO) ? CJK_FONT_KO : CJK_FONT_JA);','gfx->setFont(gLang==LANG_ZH_TW ? tpk_zh_tw_font : ((gLang==LANG_KO) ? CJK_FONT_KO : CJK_FONT_JA));')
    write('TamaPoke.ino',s.replace('"JA", "KO", "RU"','"JA", "KO", "RU", "TW"'))
