"""Use the pinned simulator's filesystem with the ESP FS methods used by our port."""
import shutil
def prepare(up,game):
    shutil.copytree(up/'desktop/shim',game/'desktop/shim')
    shim=game/'desktop/shim'
    adapt(shim,'SD_MMC.h','  void setPins','  int cardType() {return 1;}\n  void setPins')
    (shim/'SD.h').write_text('#pragma once\n#include "SD_MMC.h"\nstatic SDMMCSim &SD=SD_MMC;\n#define CARD_NONE 0\n')
    f=shim/'FS.h';s=f.read_text().replace('_f(f),','_f(f, [](FILE* p){if(p) fclose(p);}),').replace('FILE *_f = nullptr;', 'std::shared_ptr<FILE> _f;')
    for a,b in [('fread(buf, 1, n, _f)','fread(buf, 1, n, _f.get())'),('fseek(_f,','fseek(_f.get(),'),('ftell(_f)','ftell(_f.get())'),('fwrite(buf, 1, n, _f)','fwrite(buf, 1, n, _f.get())'),('fclose(_f); _f = nullptr;', '_f.reset();')]:s=s.replace(a,b)
    f.write_text(s.replace('  bool isDirectory', '  String path() const {return String("/pe/kv/")+name();}\n  void flush(){if(_f)fflush(_f.get());}\n  bool isDirectory'))
    return shim
def adapt(d,file,a,b):
    p=d/file;s=p.read_text()
    if a not in s:raise ValueError(file+': pinned simulator changed')
    p.write_text(s.replace(a,b))
