/* bench-set-arp-arm.c - freestanding ARM EABI static ARP setter (bench-only, no libc).
 * busybox ip on the box has no neigh add/replace, so the AP kernel cannot get a
 * static neighbour for the client. This sets one via ioctl(SIOCSARP) directly.
 * usage: bench-set-arp IFACE IP MAC [ADD|DEL]
 */
#define SYS_write 4
#define SYS_exit 1
#define SYS_ioctl 54
#define SYS_socket 281
#define SYS_close 6
#define AF_INET 2
#define SOCK_DGRAM 2
#define SIOCSARP 0x8955
#define ATF_COM 0x02
#define ATF_PERM 0x04

#define IFNAMSIZ 16
#define ARPHRD_ETHER 1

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

static int parse_ip4(const char *s, unsigned char *out)
{
    int v = 0, n = 0, i;
    for (i = 0; ; i++) {
        char ch = s[i];
        if (ch >= '0' && ch <= '9') { v = v * 10 + (ch - '0'); }
        else if (ch == '.' || ch == 0) {
            if (n >= 4 || v > 255) return -1;
            out[n++] = (unsigned char)v;
            v = 0;
            if (ch == 0) break;
        } else return -1;
    }
    return n == 4 ? 0 : -1;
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

__attribute__((used, noinline)) void _start_c(long argc, char **argv)
{
    int fd, i;
    unsigned char ip[4], mac[6];
    unsigned char req[128];
    long rc;

    if (argc < 4) { sys6(SYS_write, 1, (long)"usage: bench-set-arp IFACE IP MAC\n", 36, 0, 0, 0); sys6(SYS_exit, 2, 0, 0, 0, 0, 0); }
    if (parse_ip4(argv[2], ip) || parse_mac(argv[3], mac)) { sys6(SYS_write, 1, (long)"bad ip/mac\n", 11, 0, 0, 0); sys6(SYS_exit, 2, 0, 0, 0, 0, 0); }
    fd = (int)sys6(SYS_socket, AF_INET, SOCK_DGRAM, 0, 0, 0, 0);
    if (fd < 0) { sys6(SYS_write, 1, (long)"socket failed\n", 14, 0, 0, 0); sys6(SYS_exit, 1, 0, 0, 0, 0, 0); }
    for (i = 0; i < 128; i++) req[i] = 0;
    /* struct arpreq { sockaddr arp_pa (16); sockaddr arp_ha (16); int arp_flags; sockaddr arp_netmask (16); char arp_dev[16]; } */
    req[0] = AF_INET & 0xff; req[1] = (AF_INET >> 8) & 0xff;
    req[4] = ip[0]; req[5] = ip[1]; req[6] = ip[2]; req[7] = ip[3];
    req[16] = ARPHRD_ETHER & 0xff; req[17] = (ARPHRD_ETHER >> 8) & 0xff;
    for (i = 0; i < 6; i++) req[18 + i] = mac[i];
    req[32] = (ATF_COM | ATF_PERM) & 0xff; req[33] = ((ATF_COM | ATF_PERM) >> 8) & 0xff;
    for (i = 0; i < 15 && argv[1][i]; i++) req[52 + i] = (unsigned char)argv[1][i];
    rc = sys6(SYS_ioctl, fd, SIOCSARP, (long)req, 0, 0, 0);
    if (rc < 0) { sys6(SYS_write, 1, (long)"SIOCSARP failed\n", 16, 0, 0, 0); }
    else { sys6(SYS_write, 1, (long)"bench-set-arp: OK\n", 19, 0, 0, 0); }
    sys6(SYS_close, fd, 0, 0, 0, 0, 0);
    sys6(SYS_exit, rc < 0 ? 1 : 0, 0, 0, 0, 0, 0);
}

__attribute__((naked)) void _start(void)
{
    asm volatile("ldr r0, [sp]\n\tadd r1, sp, #4\n\tb _start_c\n");
}
