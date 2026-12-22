#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
bool peOpenStore();
class PePrefs {
  bool ro=true,opened=false;
  template<class T>T read(const char*k,T fallback){T value;return getBytes(k,&value,sizeof(value))==sizeof(value)?value:fallback;}
public:
  bool begin(const char*ns,bool readOnly=false){ro=readOnly;opened=ns && !strcmp(ns,"pe-k151");return opened;}
  void end(){opened=false;}
  bool isKey(const char*k){return getBytesLength(k)!=0;}
  bool clear();bool remove(const char*);
  size_t getBytesLength(const char*);size_t getBytes(const char*,void*,size_t);size_t putBytes(const char*,const void*,size_t);
  size_t putString(const char*k,const char*v){return putBytes(k,v,strlen(v)+1);}
  size_t getString(const char*k,char*out,size_t n){if(!n)return 0;out[0]=0;auto sz=getBytes(k,out,n);out[n-1]=0;return sz?sz-1:0;}
#define PE_FIELD(name,T) T get##name(const char*k,T d={}){return read<T>(k,d);} size_t put##name(const char*k,T v){return putBytes(k,&v,sizeof(v));}
  PE_FIELD(Bool,bool) PE_FIELD(Char,int8_t) PE_FIELD(UChar,uint8_t) PE_FIELD(Short,int16_t) PE_FIELD(UShort,uint16_t) PE_FIELD(UInt,uint32_t)
#undef PE_FIELD
};
