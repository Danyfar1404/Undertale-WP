// WP8.1 native buffers stay in the panel orientation with this ANGLE build.
// Convert only host framebuffer coordinates; game textures remain unrotated.
#include <windows.h>
#include <collection.h>
#include <EGL/egl.h>
#include <glad/glad.h>
#include "log.h"
#include "present.h"
static int logicalW, logicalH, surfaceW, surfaceH, turn;

void WpPresentUpdate(int width, int height) {
    logicalW = width; logicalH = height;
    surfaceW = width; surfaceH = height;
    eglQuerySurface(eglGetCurrentDisplay(), eglGetCurrentSurface(EGL_DRAW), EGL_WIDTH, &surfaceW);
    eglQuerySurface(eglGetCurrentDisplay(), eglGetCurrentSurface(EGL_DRAW), EGL_HEIGHT, &surfaceH);
    try {
        auto display = Windows::Graphics::Display::DisplayInformation::GetForCurrentView();
        int orientation = (int)display->CurrentOrientation;
        turn = orientation == 1 ? -1 : orientation == 4 ? 1 : 0;
    } catch (...) { turn = -1; }
    static bool logged;
    if (!logged) {
        logInfo("Phone presentation: logical=%dx%d EGL=%dx%d quarter-turn=%d\n",
            logicalW, logicalH, surfaceW, surfaceH, turn);
        logged = true;
    }
}
static bool IsHost() {
    GLint binding = -1;
    glGetIntegerv(GL_FRAMEBUFFER_BINDING, &binding);
    return binding == 0 && turn && logicalW > 0 && logicalH > 0;
}
void WpPresentMatrix(float* matrix) {
    if (!IsHost()) return;
    for (int column = 0; column < 4; ++column) {
        float x = matrix[column * 4], y = matrix[column * 4 + 1];
        matrix[column * 4] = turn < 0 ? y : -y;
        matrix[column * 4 + 1] = turn < 0 ? -x : x;
    }
}
static void Rectangle(int* x, int* y, int* w, int* h) {
    if (!IsHost()) return;
    float left = (float)*x / logicalW, bottom = (float)*y / logicalH;
    float width = (float)*w / logicalW, height = (float)*h / logicalH;
    *x = (int)((turn < 0 ? bottom : 1.0f - bottom - height) * surfaceW + 0.5f);
    *y = (int)((turn < 0 ? 1.0f - left - width : left) * surfaceH + 0.5f);
    *w = (int)(height * surfaceW + 0.5f);
    *h = (int)(width * surfaceH + 0.5f);
}
void WpPresentViewport(int x, int y, int w, int h) {
    Rectangle(&x, &y, &w, &h);
    glViewport(x, y, w, h);
}
void WpPresentScissor(int x, int y, int w, int h) {
    Rectangle(&x, &y, &w, &h);
    glScissor(x, y, w, h);
}
