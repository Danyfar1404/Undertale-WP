#ifndef WP_OPTIONS_H
#define WP_OPTIONS_H
#include "runner.h"
#ifdef PLATFORM_WINPHONE81
void WpOptions_init(Runner*, const char*, const char*);
bool WpOptions_open(void);
bool WpOptions_english(void);
void WpOptions_back(void);
void WpOptions_touch(int64_t, float, float, int);
void WpOptions_draw(Runner*, int, int);
#endif
#endif
