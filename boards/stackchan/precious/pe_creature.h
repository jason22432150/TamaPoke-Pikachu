#pragma once
#include <stdint.h>
#include <stddef.h>
// Original tiny paper-cut creatures, not copies of third-party monster sprites.
// Each flexes/steps for the game's twelve base actions. 16 KiB per active actor.
namespace peCreature {
constexpr unsigned W=24,H=24,Frames=2,Actions=12,Colors=5;
constexpr unsigned Bytes=7+Colors*2+Actions*(4+Frames*2+W*H*Frames);
inline void u16(uint8_t*& p,unsigned v){*p++=v&255;*p++=v>>8;}
inline bool oval(int x,int y,int cx,int cy,int w,int h){return (x-cx)*(x-cx)*h*h+(y-cy)*(y-cy)*w*w<=w*w*h*h;}
inline void palette(uint8_t*& p,unsigned identity,bool shiny){
 const unsigned swatches[]={0x4e18,0xe48c,0x9672,0xd496,0xf508,0x5d9e,0xac9c,0x766e};
 u16(p,0x2125);u16(p,swatches[(identity+(shiny?4:0))%8]);u16(p,0xff37);u16(p,0xffdf);u16(p,0x5288);
 }
inline uint8_t pixel(unsigned identity,unsigned a,unsigned frame,int x,int y){
   int u=(a==1?23-x:x),v=y+(a==8?frame*2:frame);
   int cx=12+((a==6||a==2)?int(frame):0),cy=14+(a==3||a==11?2:0),rw=6+identity%3,rh=6+(identity/3)%3;
   unsigned ink=255;
   if(oval(u,v,cx-4-int(frame),cy+rh,3,2)||oval(u,v,cx+4+int(frame),cy+rh,3,2))ink=4;
   switch((identity/5)%4){
    case 0: if(v>=3&&v<=10&&((u>=6&&u<=6+(v-3)/2)||(u<=17&&u>=17-(v-3)/2)))ink=2;break;
    case 1: if(oval(u,v,cx-7,cy-5,4,3)||oval(u,v,cx+7,cy-5,4,3))ink=2;break;
    case 2: if(oval(u,v,cx-7,cy+1,4,5)||oval(u,v,cx+7,cy+1,4,5))ink=4;break;
    case 3: if(oval(u,v,9,7,2,4)||oval(u,v,15,6,2,5))ink=2;break;
   }
   if(oval(u,v,cx,cy,rw,rh)){ink=oval(u,v,cx,cy,rw-1,rh-1)?1:0;
    if(oval(u,v,cx,cy+3,rw-3,3))ink=2;
    bool eye=(u==cx-3||u==cx+3);
    if(eye&&v==cy-2)ink=0;
    if(a!=3&&eye&&v==cy-3)ink=3;
    if(v==cy+1&&u==cx+(a==4?int(frame):0))ink=0;
   }
 return ink;
}
inline const uint8_t* thumb(unsigned id){
 // A small ring permits comparing icons from the same redraw, without heap allocations.
 static uint8_t buf[4][3+2*Colors+W*H];static unsigned next=0;
 uint8_t* out=buf[next++&3],*p=out;*p++=W;*p++=H;*p++=Colors;palette(p,id,false);
 for(int y=0;y<(int)H;y++)for(int x=0;x<(int)W;x++)*p++=pixel(id,0,0,x,y);
 return out;
}
inline bool draw(uint8_t* out,size_t n,unsigned identity,bool shiny=false){
 if(!out||n<Bytes||!identity)return false;
 auto p=out;*p++='T';*p++='P';*p++='K';*p++='2';*p++=Actions;u16(p,Colors);
 palette(p,identity,shiny);
 for(unsigned a=0;a<Actions;a++){
  *p++=a;*p++=W;*p++=H;*p++=Frames;u16(p,240);u16(p,220);
  for(unsigned frame=0;frame<Frames;frame++)for(int y=0;y<(int)H;y++)for(int x=0;x<(int)W;x++){
   *p++=pixel(identity,a,frame,x,y);
  }
 }
 return size_t(p-out)==Bytes;
}
}
