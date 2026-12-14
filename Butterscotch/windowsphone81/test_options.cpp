#define WP_OPTIONS_TEST
#include "../src/winphone81/options.c"
#undef main
#include <assert.h>
#include <stdlib.h>
static int suspended,resumed,gamePresses;
static void suspendAudio(AudioSystem*) {++suspended;}
static void resumeAudio(AudioSystem*) {++resumed;}
static void key(void*,int,bool down) {if(!WpOptions_open() && down) ++gamePresses;}
int main() {
    Runner* r=(Runner*)calloc(1,sizeof(Runner));
    AudioSystem audio={0}; AudioSystemVtable table={0};
    table.suspend=suspendAudio;table.resume=resumeAudio;audio.vtable=&table;r->audioSystem=&audio;
    const char* folder="C:\\workspace\\undertale-wp\\device-debug\\options-test";
    const char* cfg="C:\\workspace\\undertale-wp\\device-debug\\options-test\\wp-controls.cfg";
    remove(cfg);WpTouch_init(&wpTouch,key,NULL);WpOptions_init(r,folder,"C:\\test\\data.win");
    assert(sizeIndex==1 && style==0 && !WpOptions_open());
    Box left=buttons[0];WpOptions_touch(1,left.x+5,left.y+5,SDL_FINGERDOWN);
    assert(wpTouch.held[37] && gamePresses==1);
    WpOptions_touch(2,760,20,SDL_FINGERDOWN);
    assert(WpOptions_open() && !wpTouch.held[37] && suspended==1);
    assert(entrance()==0);
    WpOptions_touch(3,600,110,SDL_FINGERDOWN);WpOptions_touch(3,600,110,SDL_FINGERUP);
    assert(sizeIndex==1); // Moving tiles must not receive accidental taps.
    testClock=90;assert(entrance()>0.8f && entrance()<1);
    testClock=200;assert(entrance()==1);
    WpOptions_touch(2,760,20,SDL_FINGERUP);
    WpOptions_touch(3,600,110,SDL_FINGERDOWN);WpOptions_touch(3,600,110,SDL_FINGERUP);
    assert(sizeIndex==3 && buttons[0].w==78);
    WpOptions_touch(3,500,180,SDL_FINGERDOWN);WpOptions_touch(3,500,180,SDL_FINGERUP);
    assert(style==1);
    WpOptions_touch(3,100,335,SDL_FINGERDOWN);WpOptions_touch(3,100,335,SDL_FINGERUP);
    assert(testing && WpOptions_open());
    testClock+=200;
    left=buttons[0];WpOptions_touch(4,left.x+5,left.y+5,SDL_FINGERDOWN);
    assert(wpTouch.held[37] && gamePresses==1);
    WpOptions_back();assert(!testing && opened && !wpTouch.held[37] && resumed==0);
    WpOptions_back();assert(!opened && resumed==1);
    WpTouch_init(&wpTouch,key,NULL);WpOptions_init(r,folder,"C:\\test\\data.win");
    assert(sizeIndex==3 && style==1 && language==1);
    openMenu();testClock+=200;
    WpOptions_touch(7,600,400,SDL_FINGERDOWN);WpOptions_touch(7,600,400,SDL_FINGERUP);
    assert(language==0 && !strcmp(tr("ajustes","settings"),"ajustes"));
    WpOptions_back();WpOptions_init(r,folder,"C:\\test\\data.win");
    assert(language==0 && sizeIndex==3 && style==1);
    FILE* legacy=fopen(cfg,"w");assert(legacy);fputs("1 2 1 0",legacy);fclose(legacy);
    WpOptions_init(r,folder,"C:\\test\\data.win");
    assert(language==0 && sizeIndex==2 && style==1 && borders==0);
    FILE* f=fopen(cfg,"w");assert(f);fputs("1 999 -1 4",f);fclose(f);
    WpTouch_init(&wpTouch,key,NULL);WpOptions_init(r,folder,"C:\\test\\data.win");
    assert(sizeIndex==1 && style==0 && borders==1 && language==1);
    remove(cfg);free(r);
    viewStarted=0xfffffff0U;testClock=0x30U;
    assert(entrance()>0 && entrance()<1); // Tick wraparound remains continuous.
    puts("PASS: animation timing/input gating, pause/release, scale, D-pad, isolated test, resume and persistence.");
    return 0;
}
