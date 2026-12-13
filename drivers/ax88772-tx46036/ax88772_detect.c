/*
 * ax88772_detect.c  -  USB-Ethernet client for the KW-NT3HDT TX46036 OEM USB host
 *
 * SKELETON / toolchain-ready source. Compile with a CE 5.0 SH-4 PE toolchain
 * (CeGCC sh4-mingw32ce, or eMbedded VC++ 4 + CE5 SH4 SDK). It will NOT build with
 * a desktop gcc. Every CE/NDIS/AstLog symbol used here was VERIFIED present in this
 * unit's ROM (see ../../analysis/network-driver-re.md). Items still to confirm on a
 * dev box are marked  >>> TODO <<<  with the RE reference.
 *
 * Design: this DLL is BOTH a USB client (front-end: claim the device, move bytes
 * over the host's transport) and an NDIS miniport (back-end: present an Ethernet
 * adapter so the in-ROM TCP/IP stack + telnetd/ftpd bind). Front-end is modeled on
 * USBDISK.DLL; NDIS back-end is modeled on the in-ROM Ne2000test.dll + the stock
 * ASIX ax88772b back-end + the Linux `asix` register sequence.
 *
 * LOSE NOTHING: additive. Nothing here touches the stock driver set; removing the
 * Detect entry + bib line (or reflashing stock) fully reverts.
 */

#include <windows.h>
#include <ndis.h>          /* CE NDIS miniport API (NdisMRegisterMiniport, ...)   */

/* --- OEM in-ROM logging (AstLogApi.dll). USBDISK imports these; so do we. ------ */
/*     Signatures per the ASTLog usage pattern; confirm arg order on the dev box.  */
extern int  AstLogGetLogId(void);                         /* >>> TODO confirm sig  */
extern void AstLogMsg(int logId, const char *fmt, ...);   /* >>> TODO confirm sig  */
extern void AstLogSaveEnable(void);                       /* via logsaver.dll      */
static int  g_log;
#define LOG(...)  AstLogMsg(g_log, "ax88772: " __VA_ARGS__)

/* --- Target device IDs -------------------------------------------------------- */
#define VID_DLINK      0x2001
#define PID_DUB_E100   0x1A02      /* read live from the adapter in this build     */
#define VID_ASIX       0x0B95
static int id_match(unsigned short vid, unsigned short pid) {
    if (vid == VID_DLINK && pid == PID_DUB_E100) return 1;
    if (vid == VID_ASIX && (pid==0x772A||pid==0x772B||pid==0x7720||pid==0x7E2B)) return 1;
    return 0;
}

/*
 * ---- Host transport ----------------------------------------------------------
 * The host hands the client a context (USBDISK keeps it at a global and passes it
 * to coredll-imported wrappers that open a handle, do a control-IN, and close).
 * The exact coredll ordinals + ctx field offsets are the last RE items (doc §7a).
 * Represent them as a small vtable to be bound once named; this isolates the only
 * unknowns to one place.
 */
typedef struct {
    void *hDev;                                            /* host device handle    */
    int (*control_in)(void *hDev, unsigned char bmReqType, unsigned char bReq,
                      unsigned short wVal, unsigned short wIdx,
                      void *buf, unsigned short wLen);      /* >>> TODO bind (doc)   */
    int (*bulk_in )(void *hDev, void *buf, int len, int *done);
    int (*bulk_out)(void *hDev, void *buf, int len, int *done);
} HOST_IO;
static int host_bind(void *ctx, HOST_IO *io);              /* >>> TODO: map from ctx */

/* USB standard GET_DESCRIPTOR(device) */
static int get_device_descriptor(HOST_IO *io, unsigned char d18[18]) {
    /* bmRequestType 0x80 (D2H,std,device), bRequest 6 GET_DESCRIPTOR,
       wValue 0x0100 (DEVICE), wIndex 0, wLength 18 */
    return io->control_in(io->hDev, 0x80, 6, 0x0100, 0, d18, 18);
}

/*
 * ---- Detect entry (registered in ax88772.reg) --------------------------------
 * ABI confirmed from USBDISK!DetectUSBDisk: one ctx arg, return handle or 0.
 */
__declspec(dllexport) HANDLE DetectUSBEthernet(void *ctx)
{
    HOST_IO io; unsigned char dd[18]; unsigned short vid, pid;
    g_log = AstLogGetLogId();
    LOG("DetectUSBEthernet: ctx=%p", ctx);

    if (host_bind(ctx, &io) != 0) { LOG("host_bind failed"); return (HANDLE)0; }
    if (get_device_descriptor(&io, dd) != 0) { LOG("get dev desc failed"); return (HANDLE)0; }

    vid = (unsigned short)(dd[8]  | (dd[9]  << 8));
    pid = (unsigned short)(dd[10] | (dd[11] << 8));
    LOG("device %04x:%04x", vid, pid);
    if (!id_match(vid, pid)) return (HANDLE)0;              /* not ours -> let host continue */

    LOG("CLAIMED %04x:%04x -> bringing up NDIS", vid, pid);
    if (ndis_bringup(&io) != 0) { LOG("ndis bringup failed"); return (HANDLE)0; }
    return (HANDLE)0x1;                                     /* nonzero = claimed    */
}

/*
 * ---- NDIS miniport back-end (skeleton) ---------------------------------------
 * Register an Ethernet miniport so ndis/tcpstk/afd bind. Chip init (reset, read
 * MAC, select media/PHY, open bulk pipes) ports from Linux `asix` + ASIX binary.
 * APIs below are the exact ones Ne2000test.dll imports in this ROM.
 */
static NDIS_HANDLE g_wrapper, g_adapter;
static HOST_IO     g_io;

static NDIS_STATUS MiniportInitialize(
        PNDIS_STATUS openErr, PUINT selMedium, PNDIS_MEDIUM mediumArray,
        UINT mediumArrayLen, NDIS_HANDLE adapterCtx, NDIS_HANDLE cfgCtx)
{
    UINT i; for (i=0;i<mediumArrayLen;i++) if (mediumArray[i]==NdisMedium802_3) break;
    if (i==mediumArrayLen) return NDIS_STATUS_UNSUPPORTED_MEDIA;
    *selMedium = i;
    g_adapter = adapterCtx;
    NdisMSetAttributesEx(adapterCtx, (NDIS_HANDLE)&g_io, 0,
        NDIS_ATTRIBUTE_DESERIALIZE | NDIS_ATTRIBUTE_NO_HALT_ON_SUSPEND, NdisInterfaceInternal);
    /* >>> TODO: AX88772 init over g_io.control_in (SW reset, PHY sel, MAC read,
           RX ctl), then open bulk IN/OUT; start RX. Port from asix_bind().       */
    LOG("MiniportInitialize done");
    return NDIS_STATUS_SUCCESS;
}
static void      MiniportHalt(NDIS_HANDLE a)            { LOG("Halt"); }
static NDIS_STATUS MiniportReset(PBOOLEAN ar, NDIS_HANDLE a){ return NDIS_STATUS_SUCCESS; }
static void      MiniportSendPackets(NDIS_HANDLE a, PPNDIS_PACKET pkts, UINT n)
{
    /* >>> TODO: for each packet, prepend AX88772 TX header, bulk_out, complete.   */
}
static NDIS_STATUS MiniportQueryInfo(NDIS_HANDLE a, NDIS_OID oid, PVOID buf, ULONG len,
                                     PULONG written, PULONG needed){ return NDIS_STATUS_SUCCESS; } /* TODO OIDs */
static NDIS_STATUS MiniportSetInfo  (NDIS_HANDLE a, NDIS_OID oid, PVOID buf, ULONG len,
                                     PULONG read, PULONG needed){ return NDIS_STATUS_SUCCESS; }    /* TODO OIDs */

static int ndis_bringup(HOST_IO *io)
{
    NDIS_STATUS st; NDIS_MINIPORT_CHARACTERISTICS c;
    g_io = *io;
    NdisMInitializeWrapper(&g_wrapper, (PVOID)GetModuleHandle(NULL), NULL, NULL);
    NdisZeroMemory(&c, sizeof(c));
    c.MajorNdisVersion=5; c.MinorNdisVersion=0;
    c.InitializeHandler=MiniportInitialize; c.HaltHandler=MiniportHalt;
    c.ResetHandler=MiniportReset; c.SendPacketsHandler=MiniportSendPackets;
    c.QueryInformationHandler=MiniportQueryInfo; c.SetInformationHandler=MiniportSetInfo;
    st = NdisMRegisterMiniport(g_wrapper, &c, sizeof(c));
    LOG("NdisMRegisterMiniport -> 0x%x", st);
    return st==NDIS_STATUS_SUCCESS ? 0 : -1;
}

BOOL WINAPI DllMain(HANDLE h, DWORD reason, LPVOID r) { return TRUE; }
