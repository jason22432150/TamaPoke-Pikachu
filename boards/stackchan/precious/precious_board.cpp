#include "precious_board.h"
#include "pe_prefs.h"
static StackChanHAL board;
bool preciousBoardStart(PreciousCanvas& disp){
    tpk_boot_begin();
    if(!stackchanNvsReady()){Serial.println("K151 NVS init failed; not formatting");return false;}
    auto state=board.begin();if(state!=BootStatus::Ok || !disp.begin()){Serial.println("Board/geometry/memory check failed");return false;}
    auto &lcd=M5.Display;
    lcd.fillScreen(0);lcd.setTextColor(0xffff);lcd.setTextSize(2);lcd.setCursor(8,12);
    lcd.println("K151 Precious Edition");lcd.setTextSize(1);
    lcd.println("Tap once to start. No firmware update or motors.");
    lcd.println("Dedicated FAT32 card: /pe/ENABLE.TXT required.");
    bool released=false;
    for(;;){board.update();auto t=board.touch();if(!t.pressed)released=true; if(released&&t.pressed)break;delay(20);}
    do {board.update();delay(10);}while(board.touch().pressed);
    // No writes, formats, retries or other volumes if card is absent/unprepared.
    SPI.begin(36,35,37,4);
    if(!SD.begin(4,SPI,4000000)||!SD.exists("/pe/ENABLE.TXT")){
        lcd.println("Save card not enabled. No game data changed.");
        lcd.println("Prepare the card on a PC, then restart.");return false;
    }
    if(!peOpenStore()){lcd.println("Save storage unavailable. Stopped.");return false;}
    lcd.fillScreen(0);setenv("TZ","UTC0",1);tzset();return true;
}
void preciousBoardUpdate(){board.update();}
LogicalPoint preciousTouch(){return peWide::touch(board.touch());}
