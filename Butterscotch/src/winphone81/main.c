#include <SDL.h>
#include <SDL_system.h>
#include "loop.h"
#include "log.h"
#include "stdio_compat.h"
#include "diagnostics.h"
#include <stdarg.h>
#include <stdio.h>
static FILE* portLog;
static const char* bootStage = "Inicio";
static char lastError[1024];
static void wpSdlLog(void* unused, int category, SDL_LogPriority priority, const char* message) {
    (void)unused; (void)category;
    logInfo("SDL [%d]: %s\n", (int)priority, message);
}
void WpBootStage(const char* stage) {
    bootStage = stage;
    logInfo("BOOT: %s\n", stage);
}
const char* WpCurrentStage(void) { return bootStage; }
const char* WpLastError(void) { return lastError; }
void platformLog(const logType type, const char* format, va_list args) {
    char message[4096];
    vsnprintf(message, sizeof(message), format, args);
    if (type == LOG_TYPE_ERROR) {
        size_t have = strlen(lastError), count = strlen(message);
        const size_t capacity = sizeof(lastError) - 1;
        if (count > capacity) {
            memcpy(lastError, message + count - capacity, capacity);
            lastError[capacity] = 0;
        } else {
            if (have + count > capacity) {
                size_t discard = have + count - capacity;
                memmove(lastError, lastError + discard, have - discard);
                have -= discard;
            }
            memcpy(lastError + have, message, count + 1);
        }
    }
    if (!portLog) return;
    fprintf(portLog, "[%d] ", (int)type);
    fputs(message, portLog);
    fflush(portLog);
}
int main(int argc, char** argv) {
    char game[2048], logfile[2048];
    const char* installed = SDL_WinRTGetFSPathUTF8(SDL_WINRT_PATH_INSTALLED_LOCATION);
    const char* local = SDL_WinRTGetFSPathUTF8(SDL_WINRT_PATH_LOCAL_FOLDER);
    CommandLineArgs args;
    int result;
    (void)argc; (void)argv;
    if (!installed || !local) return 1;
    snprintf(game, sizeof(game), "%s\\gamedata\\data.win", installed);
    snprintf(logfile, sizeof(logfile), "%s\\port.log", local);
    portLog = fopen(logfile, "w");
    SDL_LogSetOutputFunction(wpSdlLog, NULL);
    WpBootStage("Start 0.2.2.0");
    logInfo("Installed: %s\nLocal: %s\n", installed, local);
    memset(&args, 0, sizeof(args));
    args.dataWinPath = game;
    args.saveFolder = local;
    args.renderer = MODERN_GL;
    // Keep Undertale's desktop behaviour; the platform handles touch separately.
    args.osType = OS_WINDOWS;
    args.speedMultiplier = 1.0;
    args.fastForwardSpeed = 4.0;
    args.exitAtFrame = -1;
    args.lazyRooms = true;
    args.lazyTextures = true;
    args.lazyAudio = true;
    args.loadType = DATAWINLOADTYPE_LOAD_PER_CHUNK;
    args.fullscreen = true;
    args.disableLogColours = true;
    SDL_SetHint(SDL_HINT_ORIENTATIONS, "LandscapeLeft LandscapeRight");
    SDL_SetHint(SDL_HINT_WINRT_HANDLE_BACK_BUTTON, "1");
    result = WpRunGuarded(&args);
    freeCommandLineArgs(&args);
    if (portLog) fclose(portLog);
    return result;
}
