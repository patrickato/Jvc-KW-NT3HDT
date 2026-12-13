/*
 * ax88772_poc.c  -  MINIMAL proof-of-concept detect client for the TX46036 host.
 *
 * Purpose: prove the whole chain end-to-end BEFORE building the real driver -
 * (1) our registry Detect\400 entry gets called by the host on USB attach, and
 * (2) a client DLL loaded from the SD card (\SD\ax88772.dll) runs. It does NOT
 * claim the device and does NOT touch NDIS, so nothing on the unit can break.
 *
 * Observability: instead of hunting the ASTLog, it simply APPENDS a line to a
 * marker file on the SD card (\SD\ax_detect.txt). After flashing, plug in any USB
 * device and check the card: if the file appears/grows, the chain works.
 *
 * Build: eMbedded Visual C++ 4.0 SP4 + Windows CE 5.0 Standard SDK, CPU = SH4,
 * as a WCE Dynamic-Link Library (see TOOLCHAIN-SETUP.md). Links coredll only -
 * no special libs. Output ax88772.dll goes on the SD card root (not in the ROM).
 *
 * Registered as ...\UHD\Detect\400 (Dll="\SD\ax88772.dll", Entry="DetectUSBEthernet").
 * Returns 0 ("not my device") so the host continues to its other detectors -
 * plugging in anything (even a USB stick) calls this and logs, with no side effects.
 */

#include <windows.h>

__declspec(dllexport) HANDLE DetectUSBEthernet(void *ctx)
{
    HANDLE h;
    DWORD  wrote;
    char   line[96];
    int    n;

    /* build a short ASCII line: "ax88772 detect invoked ctx=XXXXXXXX tick=NNNN\r\n" */
    n = wsprintfA(line, "ax88772 detect invoked ctx=%08x tick=%u\r\n",
                  (unsigned)ctx, (unsigned)GetTickCount());

    h = CreateFile(TEXT("\\SD\\ax_detect.txt"),
                   GENERIC_WRITE, FILE_SHARE_READ, NULL,
                   OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (h != INVALID_HANDLE_VALUE) {
        SetFilePointer(h, 0, NULL, FILE_END);     /* append */
        WriteFile(h, line, (DWORD)n, &wrote, NULL);
        CloseHandle(h);
    }
    return (HANDLE)0;   /* do NOT claim - host falls through to its real detectors */
}

BOOL WINAPI DllMain(HANDLE hInst, DWORD reason, LPVOID reserved)
{
    (void)hInst; (void)reason; (void)reserved;
    return TRUE;
}
