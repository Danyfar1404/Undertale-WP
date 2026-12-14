#include "touch.h"
#include <string.h>
WpTouch wpTouch;
// Keep the four drawn buttons. Fill their intervening gaps with digital
// directions so a finger can slide continuously, including diagonals.
static void slideDpad(WpTouch* t, bool* next) {
    WpTouchKey* arrows[4] = {0, 0, 0, 0};
    int i, j;
    float left, right, top, bottom, cx, cy, deadX, deadY;
    for (i = 0; i < WP_MAX_KEYS; ++i) {
        WpTouchKey* k = &t->keys[i];
        if (k->active && k->key >= 37 && k->key <= 40) arrows[k->key - 37] = k;
    }
    for (i = 0; i < 4; ++i) if (!arrows[i]) return;
    left = arrows[0]->x; right = arrows[2]->x + arrows[2]->w;
    top = arrows[1]->y; bottom = arrows[3]->y + arrows[3]->h;
    cx = (arrows[1]->x + arrows[1]->w * 0.5f + arrows[3]->x + arrows[3]->w * 0.5f) * 0.5f;
    cy = (arrows[0]->y + arrows[0]->h * 0.5f + arrows[2]->y + arrows[2]->h * 0.5f) * 0.5f;
    if (!(left < cx && cx < right && top < cy && cy < bottom)) return;
    deadX = (right - left) / 12.0f;
    deadY = (bottom - top) / 12.0f;
    for (i = 0; i < WP_MAX_FINGERS; ++i) {
        WpFinger* f = &t->fingers[i];
        bool onButton = false;
        float dx, dy, ax, ay;
        if (!f->active || f->x < left || f->x >= right || f->y < top || f->y >= bottom) continue;
        for (j = 0; j < 4; ++j) {
            WpTouchKey* k = arrows[j];
            if (f->x >= k->x && f->x < k->x + k->w && f->y >= k->y && f->y < k->y + k->h) onButton = true;
        }
        if (onButton) continue;
        dx = (f->x - cx) / (right - left);
        dy = (f->y - cy) / (bottom - top);
        if (f->x >= cx - deadX && f->x <= cx + deadX && f->y >= cy - deadY && f->y <= cy + deadY) continue;
        ax = dx < 0 ? -dx : dx; ay = dy < 0 ? -dy : dy;
        if (ax >= ay * 0.5f) next[dx < 0 ? 37 : 39] = true;
        if (ay >= ax * 0.5f) next[dy < 0 ? 38 : 40] = true;
    }
}
static void update(WpTouch* t) {
    bool next[256];
    int i, j;
    memset(next, 0, sizeof(next));
    for (i = 0; i < WP_MAX_KEYS; ++i) {
        WpTouchKey* k = &t->keys[i];
        if (!k->active) continue;
        for (j = 0; j < WP_MAX_FINGERS; ++j) {
            WpFinger* f = &t->fingers[j];
            if (f->active && f->x >= k->x && f->x < k->x + k->w &&
                f->y >= k->y && f->y < k->y + k->h) next[k->key] = true;
        }
    }
    slideDpad(t, next);
    for (i = 0; i < 256; ++i) {
        if (next[i] != t->held[i] && t->event) t->event(t->user, i, next[i]);
        t->held[i] = next[i];
    }
}
void WpTouch_init(WpTouch* t, WpKeyEvent event, void* user) {
    memset(t, 0, sizeof(*t)); t->event = event; t->user = user; t->nextId = 1;
}
int WpTouch_add(WpTouch* t, float x, float y, float w, float h, int key) {
    int i;
    if (w <= 0 || h <= 0 || key < 0 || key > 255 || t->nextId == INT32_MAX) return -1;
    for (i = 0; i < WP_MAX_KEYS; ++i) if (!t->keys[i].active) {
        WpTouchKey* k = &t->keys[i];
        k->active = true; k->id = t->nextId++; k->key = key;
        k->x = x; k->y = y; k->w = w; k->h = h;
        update(t); return k->id;
    }
    return -1;
}
void WpTouch_delete(WpTouch* t, int id) {
    int i;
    for (i = 0; i < WP_MAX_KEYS; ++i) if (t->keys[i].id == id) t->keys[i].active = false;
    update(t);
}
void WpTouch_finger(WpTouch* t, int64_t id, float x, float y, bool down) {
    int i, slot = -1;
    for (i = 0; i < WP_MAX_FINGERS; ++i) {
        if (t->fingers[i].active && t->fingers[i].id == id) { slot = i; break; }
        if (!t->fingers[i].active && slot < 0) slot = i;
    }
    if (slot < 0) return;
    t->fingers[slot].id = id; t->fingers[slot].x = x; t->fingers[slot].y = y;
    t->fingers[slot].active = down;
    update(t);
}
void WpTouch_release(WpTouch* t) {
    memset(t->fingers, 0, sizeof(t->fingers)); update(t);
}
