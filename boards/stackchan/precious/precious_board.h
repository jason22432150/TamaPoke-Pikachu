#pragma once
#include <Arduino_GFX_Library.h>
#include "stackchan_hal.h"
#include "pe_landscape.h"
#include "nvs_guard.h"
#include "boot_trace.h"
#include <SD.h>
#include <SPI.h>
#include <algorithm>
// The upstream effects blend directly into a contiguous, logical RGB565 image.
// Never return a physical 240px buffer to a 466px-stride caller.
class PreciousCanvas final: public Arduino_GFX {
    uint16_t* frame=nullptr;
    uint16_t xs[VIEW_SIZE]{}, strip[peWide::Width*4]{};
public:
    PreciousCanvas():Arduino_GFX(GAME_SIZE,GAME_SIZE){}
    bool begin(int32_t = GFX_NOT_DEFINED) override {
        frame=(uint16_t*)heap_caps_calloc(GAME_SIZE*GAME_SIZE,sizeof(uint16_t),MALLOC_CAP_SPIRAM|MALLOC_CAP_8BIT);
        for(int x=0;x<VIEW_SIZE;x++)xs[x]=logicalAxis(x);
        return frame!=nullptr;
    }
    uint16_t* getFramebuffer(){return frame;}
    void writePixelPreclipped(int16_t x,int16_t y,uint16_t c) override {
        if(frame && unsigned(x)<GAME_SIZE && unsigned(y)<GAME_SIZE)frame[y*GAME_SIZE+x]=c;
    }
    void writeFillRectPreclipped(int16_t x,int16_t y,int16_t w,int16_t h,uint16_t c) override {
        int a=std::max(0,int(x)), b=std::min(GAME_SIZE,int(x)+w);
        if(!frame || a>=b)return;
        for(int yy=std::max(0,int(y)),end=std::min(GAME_SIZE,int(y)+h);yy<end;++yy)
            std::fill(frame+yy*GAME_SIZE+a,frame+yy*GAME_SIZE+b,c);
    }
    void writeFastVLine(int16_t x,int16_t y,int16_t n,uint16_t c) override {writeFillRectPreclipped(x,y,1,n,c);}
    void writeFastHLine(int16_t x,int16_t y,int16_t n,uint16_t c) override {writeFillRectPreclipped(x,y,n,1,c);}
    void flush(bool=false) override {
        if(!frame)return;
        bool swap=M5.Display.getSwapBytes(); M5.Display.setSwapBytes(true);M5.Display.startWrite();
        const auto view=peView();
        for(int y=0;y<peWide::Height;y+=4){
            for(int i=0;i<4;++i)peWide::row(frame,strip+i*peWide::Width,y+i,xs,view);
            M5.Display.pushImage(0,y,peWide::Width,4,strip);
        }
        M5.Display.endWrite(); M5.Display.setSwapBytes(swap);
    }
};
struct PreciousPanel{void setBrightness(uint8_t x){M5.Display.setBrightness(x);}};
bool preciousBoardStart(PreciousCanvas&);
void preciousBoardUpdate();
LogicalPoint preciousTouch();
