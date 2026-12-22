"""Make the small physical-pixel navigation font from the same pinned GNU Unifont."""
import re,sys
from pathlib import Path
base=Path(__file__).parent
labels=(base/'pe_landscape.h').read_text()
need=set(map(ord,''.join(chr(i) for i in range(32,127))+''.join(c for c in labels if ord(c)>127)))
s=Path(sys.argv[1]).read_text(errors='replace')
rows=[]
for enc,w,bits in re.findall(r'^ENCODING (\d+)\n[^\n]*\nDWIDTH (\d+) 0\nBBX [^\n]*\nBITMAP *\n([0-9a-fA-F\n]+?)\nENDCHAR',s,re.M):
 c=int(enc)
 if c in need:
  need.remove(c);assert len(bits.splitlines())==16 and int(w) in (8,16)
  rows.append((c,'{'+enc+','+w+',{'+','.join('0x'+a for a in bits.splitlines())+'}}'))
assert not need,need
out='// GNU Unifont 15.1.05 subset; SIL OFL 1.1. See THIRD_PARTY_NOTICES.md.\n#pragma once\nstruct PeGlyph{uint16_t c;uint8_t w;uint16_t row[16];};\nstatic constexpr PeGlyph peGlyphs[]={\n'+',\n'.join(r for c,r in sorted(rows))+'\n};\n'
(base/'pe_rail_font.h').write_text(out)
