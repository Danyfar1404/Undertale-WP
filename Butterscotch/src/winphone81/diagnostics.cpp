// Diagnostic launcher for the experimental WP8.1 build.
#include <windows.h>
#include <collection.h>
#include <SDL.h>
#include "loop.h"
#include "log.h"
#include "stdio_compat.h"
#include "diagnostics.h"
#include "options.h"

static unsigned long faultCode;
static void* faultAddress;
struct WpFatalAbort {};
__declspec(noreturn) void WpAbort(void) { throw WpFatalAbort(); }

static int RecordFault(EXCEPTION_POINTERS* info) {
    if (info->ExceptionRecord->ExceptionCode == 0xe06d7363)
        return EXCEPTION_CONTINUE_SEARCH;
    faultCode = info->ExceptionRecord->ExceptionCode;
    faultAddress = info->ExceptionRecord->ExceptionAddress;
    logError("Native exception 0x%08lX at %p; stage %s\n",
             faultCode, faultAddress, WpCurrentStage());
    return EXCEPTION_EXECUTE_HANDLER;
}

static int RunSeh(CommandLineArgs* args) {
    __try {
        return loop(*args, "ButterscotchWP.exe");
    } __except (RecordFault(GetExceptionInformation())) {
        return 1;
    }
}

static void ShowFailure(int result) {
    char message[1800];
    wchar_t wide[1800];
    snprintf(message, sizeof(message),
        WpOptions_english()?"Stage: %s\nResult: %d\nException: 0x%08lX\nAddress: %p\n\n%s\n\nLog: port.log":
        "Etapa: %s\nResultado: %d\nExcepcion: 0x%08lX\nDireccion: %p\n\n%s\n\nRegistro: port.log",
        WpCurrentStage(), result, faultCode, faultAddress, WpLastError());
    MultiByteToWideChar(CP_UTF8, 0, message, -1, wide, 1800);
    try {
        auto dialog = ref new Windows::UI::Popups::MessageDialog(
            ref new Platform::String(wide), WpOptions_english()?L"Undertale WP: startup error":L"Undertale WP: error de arranque");
        auto operation = dialog->ShowAsync();
        auto window = Windows::UI::Core::CoreWindow::GetForCurrentThread();
        while (operation->Status == Windows::Foundation::AsyncStatus::Started) {
            window->Dispatcher->ProcessEvents(
                Windows::UI::Core::CoreProcessEventsOption::ProcessAllIfPresent);
            SDL_Delay(10);
        }
    } catch (...) {
        logError("Could not display diagnostic dialog\n");
    }
}

int WpRunGuarded(CommandLineArgs* args) {
    int result = 1;
    try {
        auto coreWindow = Windows::UI::Core::CoreWindow::GetForCurrentThread();
        auto display = Windows::Graphics::Display::DisplayInformation::GetForCurrentView();
        logInfo("Phone display: bounds %.0fx%.0f; orientation=%d; native=%d; scale=%.3f\n",
            coreWindow->Bounds.Width, coreWindow->Bounds.Height,
            (int)display->CurrentOrientation, (int)display->NativeOrientation, display->RawPixelsPerViewPixel);
        result = RunSeh(args);
    } catch (const WpFatalAbort&) {
        faultCode = 0xe0000001;
    } catch (Platform::Exception^ error) {
        faultCode = (unsigned long)error->HResult;
        logError("WinRT exception 0x%08lX; stage %s\n", faultCode, WpCurrentStage());
    } catch (...) {
        logError("C++ exception; stage %s\n", WpCurrentStage());
    }
    if (result != 0) ShowFailure(result);
    return result;
}
