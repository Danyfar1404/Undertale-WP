#ifndef WP_PRESENT_H
#define WP_PRESENT_H
#ifdef PLATFORM_WINPHONE81
void WpPresentUpdate(int width, int height);
void WpPresentMatrix(float* matrix);
void WpPresentViewport(int x, int y, int width, int height);
void WpPresentScissor(int x, int y, int width, int height);
#ifdef WP_PRESENT_WRAP
#undef glViewport
#undef glScissor
#define glViewport WpPresentViewport
#define glScissor WpPresentScissor
#endif
#endif
#endif
