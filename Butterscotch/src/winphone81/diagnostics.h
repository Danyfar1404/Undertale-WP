#ifndef WP81_DIAGNOSTICS_H
#define WP81_DIAGNOSTICS_H
#ifdef PLATFORM_WINPHONE81
void WpBootStage(const char* stage);
const char* WpCurrentStage(void);
const char* WpLastError(void);
int WpRunGuarded(CommandLineArgs* args);
#else
#define WpBootStage(stage) ((void)0)
#endif
#endif
