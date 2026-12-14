#include <SDL.h>
#include <glad/glad.h>
#include "options.h"
#include "touch.h"
#include "renderer.h"
#include "runner_keyboard.h"
#include "gl_renderer.h"
#include "image_decoder.h"
#include "stdio_compat.h"
#include <stdio.h>
#include <string.h>

static Runner* game;
static bool opened, testing;
static Uint32 viewStarted;
#ifdef WP_OPTIONS_TEST
static Uint32 testClock;
static Uint32 uiTicks(void) {return testClock;}
#else
static Uint32 uiTicks(void) {return SDL_GetTicks();}
#endif
static float entrance(void) {
    float t=(float)(Uint32)(uiTicks()-viewStarted)/180.0f;
    if(t>=1) return 1;
    return 1-(1-t)*(1-t)*(1-t);
}
static int sizeIndex = 1, style, borders = 1, language=1, ids[8];
static const char* tr(const char* es,const char* en) {return language?en:es;}
static char configPath[2048], assetPath[2048];
static int64_t menuFinger = -1;
static int pressedAction = -1, borderSurface = -1, loadedZone = -2, attemptedZone = -2;
static const float sizes[] = {0.75f, 1.0f, 1.25f, 1.5f};
static const int codes[] = {37,38,39,40,90,88,67,13};
static const char* labels[] = {"<","^",">","v","Z","X","C","enter"};
typedef struct { float x,y,w,h; } Box;
static Box buttons[8];
static int zoneStarts[7];
static bool inside(Box b, float x, float y) { return x>=b.x && y>=b.y && x<b.x+b.w && y<b.y+b.h; }
static Box box(float x,float y,float w,float h) { Box b={x,y,w,h}; return b; }

static void save(void) {
    FILE* f=fopen(configPath,"w");
    if(f) { fprintf(f,"2 %d %d %d %d\n",sizeIndex,style,borders,language); fclose(f); }
}
static void layout(void) {
    int i; float s=sizes[sizeIndex], cell=(style?52.0f:56.0f)*s;
    float x=12, y=468-(2*cell+52*s);
    buttons[0]=box(x,y+cell,52*s,52*s);
    buttons[1]=box(x+cell,y,52*s,52*s);
    buttons[2]=box(x+2*cell,y+cell,52*s,52*s);
    buttons[3]=box(x+cell,y+2*cell,52*s,52*s);
    buttons[4]=box(788-52*s,468-52*s,52*s,52*s);
    buttons[5]=box(788-108*s,468-108*s,52*s,52*s);
    buttons[6]=box(788-52*s,468-164*s,52*s,52*s);
    buttons[7]=box(788-76*s,60,76*s,40*s);
    WpTouch_release(&wpTouch);
    for(i=0;i<8;++i) {
        if(ids[i]>=0) WpTouch_delete(&wpTouch,ids[i]);
        ids[i]=WpTouch_add(&wpTouch,buttons[i].x,buttons[i].y,buttons[i].w,buttons[i].h,codes[i]);
    }
}
void WpOptions_init(Runner* runner,const char* folder,const char* dataPath) {
    FILE* f; int version, sz, st, br, lang=0, i;
    game=runner; opened=testing=false; menuFinger=-1;
    viewStarted=uiTicks();
    sizeIndex=1; style=0; borders=1; language=1; borderSurface=-1; loadedZone=attemptedZone=-2;
    snprintf(configPath,sizeof(configPath),"%s\\wp-controls.cfg",folder);
    strncpy(assetPath,dataPath,sizeof(assetPath)-1);
    assetPath[sizeof(assetPath)-1]=0;
    for(i=(int)strlen(assetPath)-1;i>=0;--i) if(assetPath[i]=='/' || assetPath[i]=='\\') {assetPath[i]=0;break;}
    f=fopen(configPath,"r");
    if(f) {
        if(fscanf(f,"%d %d %d %d",&version,&sz,&st,&br)==4 && (version==1 || version==2) && sz>=0 && sz<4 && st>=0 && st<2 && br>=0 && br<2) {
            sizeIndex=sz;style=st;borders=br;
            language=0; // Existing version-1 installations used Spanish.
            if(version==2 && fscanf(f,"%d",&lang)==1 && lang>=0 && lang<=1) language=lang;
        }
        fclose(f);
    }
    for(i=0;i<8;++i) ids[i]=-1;
    {
        const char* names[]={"room_area1","room_tundra1","room_water1","room_fire1",
            "room_castle_elevatorout","room_truelab_elevatorinside","room_truelab_power"};
        for(i=0;i<7;++i) {
            zoneStarts[i]=-1;
            if(runner->dataWin) for(unsigned int j=0;j<runner->dataWin->room.count;++j)
                if(runner->dataWin->room.rooms[j].name && !strcmp(runner->dataWin->room.rooms[j].name,names[i])) zoneStarts[i]=j;
        }
    }
    layout();
}
bool WpOptions_open(void) {return opened;}
bool WpOptions_english(void) {return language!=0;}
static void openMenu(void) {
    WpTouch_release(&wpTouch);
    opened=true; testing=false; pressedAction=-1; menuFinger=-1;
    viewStarted=uiTicks();
    game->audioSystem->vtable->suspend(game->audioSystem);
}
void WpOptions_back(void) {
    if(!opened) return;
    WpTouch_release(&wpTouch);
    menuFinger=-1;pressedAction=-1;
    if(testing) { testing=false; viewStarted=uiTicks(); return; }
    save(); opened=false;
    game->audioSystem->vtable->resume(game->audioSystem);
}
static int hit(float x,float y) {
    int i;
    if(inside(box(664,12,120,44),x,y)) return 2;
    if(testing) return -1;
    for(i=0;i<4;++i) if(inside(box(160+i*140,88,128,48),x,y)) return 10+i;
    for(i=0;i<2;++i) if(inside(box(160+i*280,158,268,48),x,y)) return 20+i;
    if(inside(box(560,228,160,44),x,y)) return 30;
    if(inside(box(24,308,360,64),x,y)) return 40;
    if(inside(box(408,308,312,64),x,y)) return 41;
    if(inside(box(560,382,160,44),x,y)) return 50;
    return -1;
}
static void action(int id) {
    if(id==2) {WpOptions_back();return;}
    if(id>=10 && id<=13) {sizeIndex=id-10;layout();}
    if(id>=20 && id<=21) {style=id-20;layout();}
    if(id==30) borders=!borders;
    if(id==40) {WpTouch_release(&wpTouch);testing=true;viewStarted=uiTicks();}
    if(id==41) {sizeIndex=1;style=0;borders=1;layout();}
    if(id==50) language=!language;
    save();
}
void WpOptions_touch(int64_t id,float x,float y,int type) {
    bool down=type!=SDL_FINGERUP;
    if(!opened) {
        if(type==SDL_FINGERDOWN && inside(box(736,8,56,44),x,y)) {openMenu();return;}
        WpTouch_finger(&wpTouch,id,x,y,down);return;
    }
    // The drawn panel is still moving; don't activate its final-position tiles.
    if((Uint32)(uiTicks()-viewStarted)<180) return;
    if(type==SDL_FINGERDOWN && hit(x,y)>=0) {menuFinger=id;pressedAction=hit(x,y);return;}
    if(menuFinger==id) {
        if(type==SDL_FINGERUP) {
            int selected=pressedAction;
            menuFinger=-1;pressedAction=-1;
            if(selected==hit(x,y)) action(selected);
        }
        return;
    }
    if(testing) WpTouch_finger(&wpTouch,id,x,y,down);
}

#ifndef WP_OPTIONS_TEST
static float uiAlpha=1,uiSlide=0;
static void rect(Renderer* r,Box b,unsigned int color,float alpha,bool outline=false) {
    r->vtable->drawRectangle(r,b.x+uiSlide,b.y,b.x+b.w+uiSlide,b.y+b.h,color,alpha*uiAlpha,outline);
}
static void rounded(Renderer* r,Box b,float radius,unsigned int color,float alpha,bool outline=false) {
    float saved=r->drawAlpha;r->drawAlpha=alpha*uiAlpha;
    Renderer_drawRoundRectColor(r,b.x+uiSlide,b.y,b.x+b.w+uiSlide,b.y+b.h,radius,radius,color,color,outline);
    r->drawAlpha=saved;
}
static void disc(Renderer* r,Box b,unsigned int color,float alpha,bool outline=false) {
    float saved=r->drawAlpha;r->drawAlpha=alpha*uiAlpha;
    Renderer_drawCircleColor(r,b.x+b.w/2+uiSlide,b.y+b.h/2,b.w/2-1,color,color,outline);
    r->drawAlpha=saved;
}
static void line(Renderer* r,float x1,float y1,float x2,float y2,float width,unsigned int color,float alpha) {
    r->vtable->drawLine(r,x1+uiSlide,y1,x2+uiSlide,y2,width,color,alpha*uiAlpha);
}
static void text(Renderer* r,const char* value,float x,float y,float scale=1.15f,unsigned int color=0xffffff) {
    r->vtable->drawTextUI(r,value,x+uiSlide,y,scale,scale,0,color,color,color,color,uiAlpha,-1);
}
static void tile(Renderer* r,Box b,const char* value,bool selected) {
    rect(r,b,selected?0xd77800:0x303030,1);
    if(!selected) rect(r,b,0x808080,1,true);
    text(r,value,b.x+16,b.y+9);
}
static int zone(void) {
    const char* n=game->currentRoom?game->currentRoom->name:"";
    int id=game->currentRoomIndex;
    // Resolve range starts by room name, so house interiors and connecting
    // rooms retain the same border even when their names lack the area prefix.
    if(zoneStarts[0]>=0 && id>=zoneStarts[0] && id<zoneStarts[1]) return 0;
    if(zoneStarts[1]>=0 && id>=zoneStarts[1] && id<zoneStarts[2]) return 1;
    if(zoneStarts[2]>=0 && id>=zoneStarts[2] && id<zoneStarts[3]) return 2;
    if(zoneStarts[3]>=0 && id>=zoneStarts[3] && id<zoneStarts[4]) return 3;
    if(zoneStarts[5]>=0 && id>=zoneStarts[5] && id<=zoneStarts[6]) return 5;
    if(zoneStarts[4]>=0 && id>=zoneStarts[4] && id<zoneStarts[5] && !strstr(n,"outside")) return 4;
    if(strstr(n,"truelab")) return 5;
    if(strstr(n,"ruins") || strstr(n,"toriel")) return 0;
    if(strstr(n,"tundra") || strstr(n,"snowdin")) return 1;
    if(strstr(n,"water")) return 2;
    if(strstr(n,"fire") || strstr(n,"core")) return 3;
    if(strstr(n,"castle") || strstr(n,"asgore")) return 4;
    return -1;
}
static void prepareBorder(Renderer* r) {
    static const char* names[]={"ruins","snowdin","waterfall","hotland","castle","truelab"};
    int z=zone(),w,h; char path[2300]; FILE* f; long size; unsigned char *data,*rgba;
    GLRenderer* gl=(GLRenderer*)r;
    if(!borders || z<0 || z==attemptedZone) return;
    attemptedZone=z; loadedZone=-2;
    snprintf(path,sizeof(path),"%s\\wp\\borders\\%s.png",assetPath,names[z]);
    f=fopen(path,"rb"); if(!f) return;
    fseek(f,0,SEEK_END);size=ftell(f);rewind(f);
    if(size<=0 || size>2000000) {fclose(f);return;}
    data=(unsigned char*)malloc(size);
    if(!data) {fclose(f);return;}
    if(fread(data,1,size,f)!=(size_t)size) {fclose(f);free(data);return;}
    fclose(f);
    rgba=ImageDecoder_decodeToRgba(data,size,false,&w,&h);free(data);
    if(!rgba) return;
    if(w!=160 || h!=480) {free(rgba);return;}
    if(borderSurface<0) borderSurface=r->vtable->createSurface(r,w,h);
    if(borderSurface>=0) {
        GLint oldTexture; glGetIntegerv(GL_TEXTURE_BINDING_2D,&oldTexture);
        glBindTexture(GL_TEXTURE_2D,gl->surfaceTexture[borderSurface]);
        glTexSubImage2D(GL_TEXTURE_2D,0,0,0,w,h,GL_RGBA,GL_UNSIGNED_BYTE,rgba);
        glBindTexture(GL_TEXTURE_2D,oldTexture);
        loadedZone=z;
    }
    free(rgba);
}
static void drawControls(Renderer* r) {
    int i, savedPrecision=r->circlePrecision;
    r->circlePrecision=32;
    if(style) rect(r,box(buttons[1].x,buttons[0].y,buttons[0].w,buttons[0].h),0x080808,0.90f);
    for(i=0;i<8;++i) {
        Box b=buttons[i]; bool held=wpTouch.held[codes[i]];
        unsigned int fill=held?0x302010:0x080808;
        unsigned int edge=held?0xd77800:0x707070;
        if(i>=4 && i<=6) {
            disc(r,b,fill,0.92f);
            disc(r,b,edge,held?1.0f:0.55f,true);
        } else {
            float radius=(i==7?12.0f:7.0f)*sizes[sizeIndex];
            rounded(r,b,radius,fill,0.90f);
            if(!style || i>=4 || held) rounded(r,b,radius,edge,held?1.0f:0.48f,true);
        }
        if(i<4) {
            float cx=b.x+b.w/2, cy=b.y+b.h/2, s=b.w/52;
            float dx=i==0?-10.0f:i==2?10.0f:0, dy=i==1?-10.0f:i==3?10.0f:0;
            float px=dy==0?0:9*s,py=dx==0?0:9*s;
            line(r,cx-dx*s+px,cy-dy*s+py,cx+dx*s,cy+dy*s,2*s,0xffffff,0.88f);
            line(r,cx-dx*s-px,cy-dy*s-py,cx+dx*s,cy+dy*s,2*s,0xffffff,0.88f);
        } else {
            int old=r->drawHalign;r->drawHalign=1;
            text(r,labels[i],b.x+b.w/2,b.y+b.h/2-14,(i==7?1.0f:1.45f)*sizes[sizeIndex],held?0xffffff:0xe0e0e0);
            r->drawHalign=old;
        }
    }
    r->circlePrecision=savedPrecision;
}
void WpOptions_draw(Runner* runner,int width,int height) {
    Renderer* r=runner->renderer; int ha=r->drawHalign,va=r->drawValign;
    uiAlpha=1;uiSlide=0;
    if(!opened) prepareBorder(r);
    r->vtable->beginGUI(r,800,480,0,0,width,height,RENDER_TARGET_HOST_FRAMEBUFFER);
    r->drawHalign=r->drawValign=0;
    if(!opened) {
        if(borders && zone()>=0 && loadedZone==zone() && borderSurface>=0) {
            r->vtable->drawSurface(r,borderSurface,0,0,80,480,0,0,1,1,0,0xffffff,1);
            r->vtable->drawSurface(r,borderSurface,80,0,80,480,720,0,1,1,0,0xffffff,1);
        }
        drawControls(r);
        rounded(r,box(736,8,56,44),10,0x080808,0.90f);
        text(r,"...",746,9,1.8f);
    } else {
        rect(r,box(0,0,800,480),0x101010,1);
        uiAlpha=entrance();uiSlide=(1-uiAlpha)*28;
        rect(r,box(0,0,6,480),0xd77800,1);
        text(r,testing?tr("prueba de controles","control test"):tr("ajustes","settings"),24,10,2.2f);
        tile(r,box(664,12,120,44),tr("volver","back"),false);
        if(testing) {
            text(r,tr("Desliza entre botones. El juego esta en pausa.","Slide across buttons. The game is paused."),24,76,1.05f,0xbbbbbb);
            drawControls(r);
        } else {
            static const char* percentages[]={"75%","100%","125%","150%"}; int i;
            text(r,tr("escala","size"),24,98);
            for(i=0;i<4;++i) tile(r,box(160+i*140,88,128,48),percentages[i],sizeIndex==i);
            text(r,tr("tipo","style"),24,168);
            tile(r,box(160,158,268,48),tr("flechas","arrows"),style==0);
            tile(r,box(440,158,268,48),tr("cruceta","D-pad"),style==1);
            text(r,tr("marcos por zona","area borders"),24,236);
            tile(r,box(560,228,160,44),borders?tr("activados","on"):tr("desactivados","off"),borders!=0);
            tile(r,box(24,308,360,64),tr("probar controles","test controls"),testing);
            tile(r,box(408,308,312,64),tr("restablecer","reset controls"),false);
            text(r,tr("idioma de la app","app language"),24,392);
            tile(r,box(560,382,160,44),language?"English":"Espanol",false);
            text(r,tr("Guardado automatico. El idioma del juego no cambia.","Saved automatically. Game language is unchanged."),24,444,0.85f,0x888888);
        }
    }
    r->vtable->flush(r);
    uiAlpha=1;uiSlide=0;
    r->drawHalign=ha;r->drawValign=va;
    r->vtable->endGUI(r);
}
#endif
