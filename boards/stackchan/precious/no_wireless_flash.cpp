// Local USB review only. No updater, OTA linker dependencies, sector writes,
// USB mass storage or remote firmware server are linked into this target.
#include "atualiza.h"
#include "usbdisco.h"
static AtuProgresso status{};
void atuInicia(const char*,bool){} void atuTick(uint32_t){}
const char* atuVersaoAtual(){return "1.63-K151";} bool atuDisponivel(){return false;}
const char* atuVersaoNova(){return "";} uint32_t atuBytesNova(){return 0;}
bool atuTrabalhoComeca(AtuTrabalho){return false;} bool atuTrabalhoAcabou(AtuRes*){return false;}
bool atuTrabalhando(){return false;} AtuTrabalho atuTrabalhoTipo(){return ATU_T_CHECA;}
AtuProgresso* atuProgresso(){return &status;} AtuRes atuUltimoResultado(){return ATU_CANCELADA;}
void atuZeraResultado(){} bool atuInstalada(){return false;}
void atuDefineServidor(const char*){} const char* atuServidor(){return "";}
bool usbMscBegin(){return false;}bool usbMscPrestar(bool){return false;}bool usbMscPrestada(){return false;}
uint32_t usbMscEscritos(){return 0;}bool usbMscExpulsada(){return false;}bool usbMscSerialCommand(const String&){return false;}
