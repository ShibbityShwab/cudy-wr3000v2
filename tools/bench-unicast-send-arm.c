/* bench-unicast-send-arm.c - freestanding ARM EABI raw-unicast sender (bench-only).
 * The box userspace is muslgnueabi (soft-float EABI) while our cross toolchain is
 * gnueabihf; this binary avoids libc entirely (direct ARM EABI syscalls) so ABI does
 * not matter. Sends COUNT 64-B Ethernet frames (ethertype 0x0800) from IFACE to DA.
 * usage: bench-unicast-send IFACE DA_MAC SA_MAC COUNT
 * build: arm-none-linux-gnueabihf-gcc -nostdlib -static -O2 -march=armv7-a ...
 */
#define SYS_write 4
#define SYS_exit 1
#define SYS_ioctl 54
#define SYS_socket 281
#define SYS_sendto 290
#define SYS_close 6
#define AF_PACKET 17
#define SOCK_RAW 3
#define SIOCGIFINDEX 0x8933

static long sys6(long n, long a, long b, long c, long d, long e, long f)
{
    register long r0 asm("r0") = a;
    register long r1 asm("r1") = b;
    register long r2 asm("r2") = c;
    register long r3 asm("r3") = d;
    register long r4 asm("r4") = e;
    register long r5 asm("r5") = f;
    register long r7 asm("r7") = n;
    asm volatile("svc 0" : "+r"(r0) : "r"(r1), "r"(r2), "r"(r3), "r"(r4), "r"(r5), "r"(r7) : "memory");
    return r0;
}

static int parse_mac(const char *s, unsigned char *m)
{
    int i, hi, lo, n = 0;
    for (i = 0; i < 6; i++) {
        hi = *s++; if (hi >= '0' && hi <= '9') hi -= '0'; else if (hi >= 'a' && hi <= 'f') hi = hi - 'a' + 10; else if (hi >= 'A' && hi <= 'F') hi = hi - 'A' + 10; else return -1;
        lo = *s++; if (lo >= '0' && lo <= '9') lo -= '0'; else if (lo >= 'a' && lo <= 'f') lo = lo - 'a' + 10; else if (lo >= 'A' && lo <= 'F') lo = lo - 'A' + 10; else return -1;
        m[n++] = (unsigned char)((hi << 4) | lo);
        if (i < 5 && *s++ != ':') return -1;
    }
    return 0;
}

static int atoi_s(const char *s)
{
    int v = 0;
    while (*s >= '0' && *s <= '9') v = v * 10 + (*s++ - '0');
    return v;
}

static void puts_s(const char *s)
{
    int n = 0;
    while (s[n]) n++;
    sys6(SYS_write, 1, (long)s, n, 0, 0, 0);
}

__attribute__((used, noinline)) void _start_c(long argc, char **argv)
{
    int n, i, fd, ifidx = -1, sent = 0, flen;
    unsigned char da[6], sa[6], frame[256];
    unsigned char req[40];
    unsigned char sll[32];

    if (argc < 5) { puts_s("usage: bench-unicast-send IFACE DA SA COUNT [LEN]\n"); sys6(SYS_exit, 2, 0, 0, 0, 0, 0); }
    if (parse_mac(argv[2], da) || parse_mac(argv[3], sa)) { puts_s("bad mac\n"); sys6(SYS_exit, 2, 0, 0, 0, 0, 0); }
    n = atoi_s(argv[4]);
    if (n < 1) n = 1;
    flen = (argc >= 6) ? atoi_s(argv[5]) : 64;
    if (flen < 60) flen = 60;
    if (flen > 256) flen = 256;
    fd = (int)sys6(SYS_socket, AF_PACKET, SOCK_RAW, 0x0008, 0, 0, 0); /* htons(0x0800) on LE */
    if (fd < 0) { puts_s("socket failed\n"); sys6(SYS_exit, 1, 0, 0, 0, 0, 0); }
    {
        int k;
        for (k = 0; k < 40; k++) req[k] = 0;
        for (k = 0; k < 15 && argv[1][k]; k++) req[k] = (unsigned char)argv[1][k];
        if (sys6(SYS_ioctl, fd, SIOCGIFINDEX, (long)req, 0, 0, 0) < 0) { puts_s("SIOCGIFINDEX failed\n"); sys6(SYS_exit, 1, 0, 0, 0, 0, 0); }
        ifidx = (int)((unsigned int)req[16] | ((unsigned int)req[17] << 8) | ((unsigned int)req[18] << 16) | ((unsigned int)req[19] << 24));
    }
    for (i = 0; i < 256; i++) frame[i] = 0;
    for (i = 0; i < 6; i++) frame[i] = da[i];
    for (i = 0; i < 6; i++) frame[6 + i] = sa[i];
    frame[12] = 0x08; frame[13] = 0x00;
    frame[14] = 0x45; frame[16] = 0x00; frame[17] = 0x3c; frame[22] = 64; frame[23] = 17;
    frame[26] = 0xc0; frame[27] = 0xa8; frame[28] = 0x63; frame[29] = 0x01;
    frame[30] = 0xc0; frame[31] = 0xa8; frame[32] = 0x63; frame[33] = 0x02;
    for (i = 0; i < 32; i++) sll[i] = 0;
    sll[0] = AF_PACKET & 0xff; sll[1] = (AF_PACKET >> 8) & 0xff;
    sll[4] = ifidx & 0xff; sll[5] = (ifidx >> 8) & 0xff; sll[6] = (ifidx >> 16) & 0xff; sll[7] = (ifidx >> 24) & 0xff;
    sll[11] = 6;
    for (i = 0; i < 6; i++) sll[12 + i] = da[i];
    for (i = 0; i < n; i++) {
        long rc = sys6(SYS_sendto, fd, (long)frame, flen, 0, (long)sll, 20);
        if (rc >= 0) sent++;
        { volatile int spin; for (spin = 0; spin < 200000; spin++) ; }
    }
    puts_s(sent == n ? "bench-unicast-send: OK\n" : "bench-unicast-send: PARTIAL\n");
    sys6(SYS_close, fd, 0, 0, 0, 0, 0);
    sys6(SYS_exit, sent == n ? 0 : 1, 0, 0, 0, 0, 0);
}

__attribute__((naked)) void _start(void)
{
    asm volatile("ldr r0, [sp]\n\tadd r1, sp, #4\n\tb _start_c\n");
}
