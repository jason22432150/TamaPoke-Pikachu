#include "imu.h"
#include <M5Unified.h>
static LectorGestos reader;static bool ready=false;static uint32_t last=0;
bool imuBegin(){reader.reset();ready=M5.Imu.isEnabled();return ready;}
bool imuPresente(){return ready;}
void imuTick(){if(!ready || millis()-last<20)return;last=millis();float x,y,z;
 if(M5.Imu.getAccel(&x,&y,&z))reader.muestra(x,y,z,last);}
Gestos imuGestos(){return ready?reader.leer():Gestos();}
float imuModulo(){return reader.ultimoModulo();}
void imuEixos(float*x,float*y,float*z){reader.eixos(x,y,z);}
