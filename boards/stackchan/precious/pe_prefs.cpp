#include "pe_prefs.h"
#include <SD.h>
#include <cctype>
#include <cstdio>
#include <initializer_list>
// The K151 has only 16 KiB of factory NVS. All gameplay records belong on
// the owner's explicitly enabled removable card, never in legacy namespaces.
static bool paths(const char*k,char(&p)[40],char(&old)[44],char(&tmp)[44]){
 if(!k||!*k||strlen(k)>15)return false;
 for(auto s=k;*s;++s)if(!isalnum((unsigned char)*s)&&*s!='_')return false;
 snprintf(p,sizeof p,"/pe/kv/%s",k);snprintf(old,sizeof old,"%s.b",p);snprintf(tmp,sizeof tmp,"%s.t",p);return true;
}
static File openValue(const char*k){char p[40],b[44],t[44];if(!paths(k,p,b,t))return File();auto f=SD.open(p,FILE_READ);return f?f:SD.open(b,FILE_READ);}
bool peOpenStore(){
 // A missing/corrupt marker is not permission to start a fresh save over an old one.
 if(SD.exists("/pe/save") || SD.exists("/pe/boxes") || SD.exists("/pe/troca")){
  auto f=openValue("init");uint8_t init=0;
  if(!f || f.size()!=1 || f.read(&init,1)!=1 || init!=1)return false;
 }
 if(!SD.exists("/pe/kv") && !SD.mkdir("/pe/kv"))return false;
 auto dir=SD.open("/pe/kv");return dir && dir.isDirectory();
}
size_t PePrefs::getBytesLength(const char*k){if(!opened)return 0;auto f=openValue(k);return f?f.size():0;}
size_t PePrefs::getBytes(const char*k,void*v,size_t n){if(!opened||!v)return 0;auto f=openValue(k);if(!f||f.size()>n)return 0;return f.read((uint8_t*)v,f.size());}
size_t PePrefs::putBytes(const char*k,const void*v,size_t n){
 char p[40],b[44],t[44];if(!opened||ro||!v||!n||n>65536||!paths(k,p,b,t))return 0;
 const auto *src=(const uint8_t*)v;auto cur=openValue(k);
 if(cur && cur.size()==n){uint8_t buf[64];size_t pos=0;
  while(pos<n){size_t z=n-pos;if(z>sizeof buf)z=sizeof buf;if(cur.read(buf,z)!=z||memcmp(buf,src+pos,z))break;pos+=z;}
  if(pos==n)return n;
 }cur.close();
 if(SD.exists(t)&&!SD.remove(t))return 0;
 auto f=SD.open(t,FILE_WRITE);if(!f)return 0;bool ok=f.write(src,n)==n;f.flush();f.close();
 if(!ok)return 0;
 // Keep old or backup readable at every rename boundary.
 if(SD.exists(p)){if(SD.exists(b)&&!SD.remove(b))return 0;if(!SD.rename(p,b))return 0;}
 return SD.rename(t,p)?n:0;
}
bool PePrefs::remove(const char*k){
 char p[40],b[44],t[44];if(!opened||ro||!paths(k,p,b,t))return false;
 for(const char* f:{t,b,p})if(SD.exists(f)&&!SD.remove(f))return false;
 return true;
}
bool PePrefs::clear(){
 if(!opened||ro)return false;
 auto dir=SD.open("/pe/kv");if(!dir || !dir.isDirectory())return false;File f;
 while((f=dir.openNextFile())){if(f.isDirectory())return false;String p=f.path();f.close();if(!p.startsWith("/pe/kv/")||!SD.remove(p.c_str()))return false;}return true;
}
