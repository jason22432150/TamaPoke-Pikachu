// Compiled once, after the pinned main sketch; shortcuts re-use game navigation.
// Do not change game state simply to display a screen title.
extern uint8_t atTela;
PeScene peScene() {
 if(apagarUntil)return PE_DIALOG;
 if(introOpen || pet.awaitingStarter())return PE_START;
 if(trocaOpen && !(bt.open && bt.pvp))return PE_LINK;
 if(bt.open)return !bt.dupla&&!bt.pvp&&bt.phase==BP_CHOOSE?PE_MOVE:PE_BATTLE;
 if(avOpen || rematchOpen)return PE_ADVENTURE;
 if(atOpen)return atTela==5?PE_MINE:PE_ACT;
 if(galleryOpen)return PE_DEX;
 if(gymOpen)return PE_TRAIN;
 if(mapOpen)return PE_MAP;
 if(kbOpen || quizOpen || pet.ceremony || choiceKind || confirmUntil || determUntil)return PE_DIALOG;
 if(clockOpen && resetStep)return PE_DIALOG;
 if(clockOpen)return !redeTela&&!manualQrOpen?PE_SETTINGS:PE_PRIVATE;
 if(cardOpen)return cardSolo||abilShown||darItemId||bankSoltar>=0?PE_DETAIL:cardPage==4?(bankView?PE_BOX:PE_TEAM):cardPage==3?PE_BAG:PE_CARD;
 if(feedMenuUntil)return PE_FOOD;
 return casaLivre()?PE_HOME:PE_PET;
}
PeView peView(){PeScene s=peScene();return {s,gLang==LANG_ZH_TW,(uint8_t)(pet.speciesId>0?pet.level():0),pet.fullness,pet.energy};}
void peAction(PeScene s,int n){
 if(n<0||n>=3||s!=peScene())return;
 if(s==PE_HOME){if(n==0)onSwipeV(-1);else if(n==1)onSwipe(1);else onSwipeV(1);}
 else if(s==PE_CARD||s==PE_TEAM||s==PE_BOX||s==PE_BAG){if(n==2)onSwipeV(-1);else onSwipe(n? -1:1);}
 else if(s==PE_MAP){if(n==0)onSwipe(-1);else if(n==1)onSwipe(1);}
 else if(s==PE_DEX){if(n<2)onSwipe(n?-1:1);}
 else if(s==PE_SETTINGS && n==0)onSwipeV(-1);
 else if(s==PE_TRAIN && n==0)gymTap(233,35);
 else if(s==PE_MOVE && n<2)onTap(n?350:116,374);
}
