#ifndef BS_WP_TOUCH_H
#define BS_WP_TOUCH_H
#include "common.h"
#define WP_MAX_KEYS 64
#define WP_MAX_FINGERS 10
typedef struct { bool active; int id, key; float x, y, w, h; } WpTouchKey;
typedef struct { bool active; int64_t id; float x, y; } WpFinger;
typedef void (*WpKeyEvent)(void*, int, bool);
typedef struct {
    WpTouchKey keys[WP_MAX_KEYS];
    WpFinger fingers[WP_MAX_FINGERS];
    bool held[256];
    int nextId;
    WpKeyEvent event;
    void* user;
} WpTouch;
void WpTouch_init(WpTouch*, WpKeyEvent, void*);
int WpTouch_add(WpTouch*, float, float, float, float, int);
void WpTouch_delete(WpTouch*, int);
void WpTouch_finger(WpTouch*, int64_t, float, float, bool);
void WpTouch_release(WpTouch*);
extern WpTouch wpTouch;
#endif
