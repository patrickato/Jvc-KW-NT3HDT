/*
 * ax88772_poc.c  -  MINIMAL proof-of-concept detect client for the TX46036 host.
 *
 * Purpose: prove the whole approach end-to-end BEFORE building the real driver -
 * that (1) our toolchain makes a loadable SH-4 CE DLL, (2) our registry Detect\400
 * entry actually gets called by the host on USB attach, and (3) ASTLog gives us a
 * readable log. It does NOT claim the device and does NOT touch NDIS - so there is
 * nothing to go wrong on the unit beyond "a log line appears or it doesn't."
 *
 * Build with eMbedded Visual C++ 4.0 SP4 + the Windows CE 5.0 Standard SDK, CPU=SH4
 * (see POC-BUILD.md). No special libs: it resolves AstLog at runtime, so it links
 * against coredll only.
 *
 * Registered exactly like the real driver (...\UHD\Detect\400, Dll=ax88772.dll,
 * Entry=DetectUSBEthernet) so the PoC exercises the identical plumbing. Returns 0
 * ("not my device") so the host just moves on to its other detectors - plugging in
 * anything (even a USB stick) will call this and log, with no side effects.
 */

#include <windows.h>

typedef int  (*PFN_GETID)(void);
typedef void (*PFN_MSG)(int, const char *, ...);
typedef void (*PFN_SAVE)(void);

__declspec(dllexport) HANDLE DetectUSBEthernet(void *ctx)
{
    HMODULE h = LoadLibrary(TEXT("AstLogApi.dll"));   /* already in ROM */
    if (h) {
        /* CE's GetProcAddress takes a wide string */
        PFN_GETID getid = (PFN_GETID)GetProcAddress(h, TEXT("AstLogGetLogId"));
        PFN_MSG   msg   = (PFN_MSG)  GetProcAddress(h, TEXT("AstLogMsg"));
        PFN_SAVE  save  = (PFN_SAVE) GetProcAddress(h, TEXT("AstLogSaveEnable"));
        int id = getid ? getid() : 0;
        if (save) save();                             /* persist log to storage */
        if (msg)  msg(id, "AX88772-PoC: DetectUSBEthernet invoked, ctx=%p", ctx);
    }
    return (HANDLE)0;   /* do NOT claim - host continues to its other detectors */
}

BOOL WINAPI DllMain(HANDLE hInst, DWORD reason, LPVOID reserved)
{
    (void)hInst; (void)reason; (void)reserved;
    return TRUE;
}
