#include "winphone81/touch.h"
#include <assert.h>
#include <stdio.h>
static bool down[256];
static int changes;
static void key(void* unused, int code, bool held) {
    (void)unused;
    assert(down[code] != held);
    down[code] = held;
    ++changes;
}
int main(void) {
    WpTouch t;
    int left, right, other, i, before;
    WpTouch_init(&t, key, NULL);
    left = WpTouch_add(&t, 0, 0, 50, 50, 37);
    right = WpTouch_add(&t, 50, 0, 50, 50, 39);
    assert(left > 0 && right > left);
    assert(WpTouch_add(&t, 0, 0, 0, 50, 37) == -1);
    assert(WpTouch_add(&t, 0, 0, 50, 50, 256) == -1);
    WpTouch_finger(&t, 100, 10, 10, true);
    assert(down[37] && changes == 1);
    WpTouch_finger(&t, 101, 10, 10, true);
    assert(changes == 1);
    WpTouch_finger(&t, 100, 10, 10, false);
    assert(down[37] && changes == 1);
    WpTouch_finger(&t, 101, 70, 10, true);
    assert(!down[37] && down[39] && changes == 3);
    WpTouch_finger(&t, 102, 10, 10, true);
    assert(down[37] && down[39]);
    WpTouch_release(&t);
    assert(!down[37] && !down[39]);
    WpTouch_finger(&t, 103, -1, 10, true);
    assert(!down[37]);
    WpTouch_finger(&t, 103, 50, 10, true);
    assert(!down[37] && down[39]);
    WpTouch_delete(&t, right);
    assert(!down[39]);
    other = WpTouch_add(&t, 50, 0, 50, 50, 90);
    assert(other != right && down[90]);
    WpTouch_delete(&t, right);
    assert(down[90]);
    WpTouch_release(&t);
    before = changes;
    WpTouch_finger(&t, 5000, 10, 10, false);
    assert(changes == before);
    WpTouch_init(&t, key, NULL);
    WpTouch_add(&t, 8, 364, 52, 52, 37);
    WpTouch_add(&t, 64, 308, 52, 52, 38);
    WpTouch_add(&t, 120, 364, 52, 52, 39);
    WpTouch_add(&t, 64, 420, 52, 52, 40);
    WpTouch_add(&t, 514, 354, 52, 52, 88);
    WpTouch_finger(&t, 201, 90, 330, true);
    assert(down[38] && !down[39]);
    before = changes;
    WpTouch_finger(&t, 201, 90, 340, true);
    assert(down[38] && changes == before);
    WpTouch_finger(&t, 202, 530, 380, true);
    WpTouch_finger(&t, 201, 130, 345, true);
    assert(down[38] && down[39] && down[88]);
    WpTouch_finger(&t, 201, 145, 390, true);
    assert(!down[38] && down[39] && down[88]);
    WpTouch_finger(&t, 201, 90, 390, true);
    assert(!down[37] && !down[38] && !down[39] && !down[40] && down[88]);
    WpTouch_finger(&t, 201, 62, 390, true);
    assert(down[37] && down[88]); // bridge the four-pixel gap
    WpTouch_finger(&t, 201, 190, 390, true);
    assert(!down[37] && down[88]);
    WpTouch_release(&t);
    assert(!down[88]);
    WpTouch_init(&t, key, NULL);
    for (i = 0; i < WP_MAX_KEYS; ++i) assert(WpTouch_add(&t, 0, 0, 1, 1, 90) > 0);
    assert(WpTouch_add(&t, 0, 0, 1, 1, 90) == -1);
    puts("PASS: digital D-pad sliding, gaps, diagonals, neutral centre, action multitouch, release, stale ids and capacity.");
    return 0;
}
