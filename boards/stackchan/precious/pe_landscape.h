#pragma once
#include <stdint.h>
#include <cstring>
#include <cstdio>
#include "board_hal.h"
#include "pe_rail_font.h"
enum PeScene : uint8_t { PE_START, PE_HOME, PE_PET, PE_CARD, PE_TEAM, PE_BOX, PE_BAG,
 PE_MOVE, PE_BATTLE, PE_SETTINGS, PE_PRIVATE, PE_MAP, PE_DEX, PE_TRAIN, PE_ACT,
 PE_MINE, PE_FOOD, PE_ADVENTURE, PE_LINK, PE_DETAIL, PE_DIALOG };
struct PeView { PeScene scene;bool tw;uint8_t level,food,energy; };
PeView peView();PeScene peScene();void peAction(PeScene,int);
namespace peWide {
constexpr int Width=320,Height=240,Play=240,Rail=80;
struct Label{const char *en,*tw;};
static constexpr Label titles[]={
 {"Start","開始"},{"Home","首頁"},{"Partner","夥伴"},{"Profile","角色卡"},{"Team","隊伍"},{"Box","盒子"},{"Bag","背包"},
 {"Moves","招式"},{"Battle","對戰"},{"Settings","設定"},{"Settings","設定"},{"Map","地圖"},{"Dex","圖鑑"},{"Training","訓練"},
 {"Activity","活動"},{"Mining","採礦"},{"Food","食物"},{"Adventure","冒險"},{"Link","連線"},{"Details","詳細"},{"Dialog","對話"}};
static_assert(sizeof(titles)/sizeof(*titles)==PE_DIALOG+1);
static constexpr Label labels[]={{"",""},{"Profile","角色卡"},{"Map","地圖"},{"Settings","設定"},{"Previous","上一頁"},
 {"Next","下一頁"},{"Back","返回"},{"Prev move","上個招式"},{"Next move","下個招式"},{"On screen","點選畫面"},{"Food","飽食"},{"Energy","活力"}};
inline int action(PeScene s,int i){
 if(i<0||i>=3)return 0;
 if(s==PE_HOME)return 1+i;
 if(s==PE_TEAM||s==PE_CARD||s==PE_BOX||s==PE_BAG)return 4+i;
 if(s==PE_MAP)return i==0?6:i==1?5:0;
 if(s==PE_DEX)return i<2?4+i:0;
 if(s==PE_SETTINGS||s==PE_TRAIN)return i==0?6:0;
 if(s==PE_MOVE)return i<2?7+i:0;
 return 0;
}
inline int slotPx(int y){for(int i=0;i<3;i++){int top=49+i*38;if(y>=top&&y<top+32)return i;}return -1;}
inline LogicalPoint touch(TouchPoint p){
 if(!p.pressed||p.x<0||p.x>=Width||p.y<0||p.y>=Height)return {0,0,false};
 // Game x/y retain isotropic original hit coordinates; rail uses physical y.
 if(p.x>=Play)return {GAME_SIZE,p.y,true};
 return {int16_t(logicalAxis(p.x)),int16_t(logicalAxis(p.y)),true};}
inline uint32_t code(const char *&p){uint8_t c=*p++;if(c<128)return c;
 if((c&0xf0)==0xe0 && p[0]&&p[1]){uint32_t v=((c&15)<<12)|((uint8_t(p[0])&63)<<6)|(uint8_t(p[1])&63);p+=2;return v;}return '?';}
inline const PeGlyph* glyph(uint32_t c){unsigned lo=0,hi=sizeof(peGlyphs)/sizeof(*peGlyphs);
 while(lo<hi){unsigned mid=(lo+hi)/2;if(peGlyphs[mid].c<c)lo=mid+1;else hi=mid;}
 return lo<sizeof(peGlyphs)/sizeof(*peGlyphs)&&peGlyphs[lo].c==c?peGlyphs+lo:nullptr;}
inline const char *label(Label a,bool tw){return tw?a.tw:a.en;}
inline void line(uint16_t *r,int x,int w,uint16_t c){for(int i=x;i<x+w&&i<Rail;i++)if(i>=0)r[i]=c;}
inline void text(uint16_t*r,int y,int top,const char* s,uint16_t c){
 int dy=y-top;if(dy<0||dy>=16)return;int w=0;for(const char*p=s;*p;){auto g=glyph(code(p));w+=g?g->w:8;}
 int x=(Rail-w)/2;
 for(const char*p=s;*p;){auto g=glyph(code(p));if(!g){x+=8;continue;}
 for(int i=0;i<g->w;++i)if((g->row[dy]&(1<<(g->w-1-i)))&&x+i>=1&&x+i<Rail)r[x+i]=c;x+=g->w;}
}
inline void rail(uint16_t*r,int y,const PeView&v){
 constexpr uint16_t bg=0x10e5,wall=0x2591,ink=0xffff,muted=0xc69a,btn=0x21e9,edge=0x4550;
 line(r,0,Rail,bg);r[0]=wall;
 if(y<3)line(r,0,Rail,wall);text(r,y,5,"K151",muted);text(r,y,25,label(titles[v.scene],v.tw),ink);
 if(y==43)line(r,5,70,edge);
 for(int i=0;i<3;i++){int id=action(v.scene,i);if(!id)continue;int t=49+38*i;
 if(y>=t&&y<t+32){line(r,4,72,y==t||y==t+31?edge:btn);r[4]=r[75]=edge;text(r,y,t+8,label(labels[id],v.tw),ink);}}
 if(!action(v.scene,0))text(r,y,85,label(labels[9],v.tw),muted);
 if(y==168)line(r,5,70,edge);
 if(!v.level){text(r,y,188,"TamaPoke",muted);return;}
 char lv[11];if(y>=173&&y<189){snprintf(lv,sizeof(lv),"Lv.%u",(unsigned)v.level);text(r,y,173,lv,ink);}
 for(int i=0;i<2;i++){int t=190+i*23;text(r,y,t,label(labels[10+i],v.tw),muted);
 if(y>=t+16&&y<t+20){line(r,9,62,edge);unsigned val=i?v.energy:v.food;if(val>100)val=100;line(r,9,int(val*62/100),i?0x7e7f:0x9e88);}}
}
inline void row(const uint16_t*frame,uint16_t*out,int y,const uint16_t*xmap,const PeView&v){
 scaleGameRow(frame,out,y,xmap);rail(out+Play,y,v);}
}
inline int peSlot(int physicalY){return peWide::slotPx(physicalY);}
