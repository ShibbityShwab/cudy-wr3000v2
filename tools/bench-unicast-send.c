/* bench-unicast-send.c - bench-only raw Ethernet unicast sender (no vendor code).
 * Sends COUNT raw Ethernet frames (ethertype 0x0800, harmless payload) from IFACE to
 * DA via AF_PACKET, so the AP driver sees a locally-generated unicast data frame even
 * when the box kernel cannot resolve ARP (busybox ip has no neigh add/replace).
 * usage: bench-unicast-send IFACE DA_MAC COUNT [ETHERTYPE]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
#include <net/if.h>
#include <linux/if_packet.h>
#include <linux/if_ether.h>
#include <arpa/inet.h>

static int parse_mac(const char *s, unsigned char *mac)
{
    int i, v[6];
    if (sscanf(s, "%x:%x:%x:%x:%x:%x", &v[0], &v[1], &v[2], &v[3], &v[4], &v[5]) != 6)
        return -1;
    for (i = 0; i < 6; i++) mac[i] = (unsigned char)v[i];
    return 0;
}

int main(int argc, char **argv)
{
    int fd, i, n, ifidx, sent = 0;
    unsigned char da[6], sa[6], frame[64];
    unsigned short et = 0x0800;
    struct ifreq ifr;
    struct sockaddr_ll sll;

    if (argc < 4) { fprintf(stderr, "usage: %s IFACE DA_MAC COUNT [ETHERTYPE]\n", argv[0]); return 2; }
    if (parse_mac(argv[2], da) != 0) { fprintf(stderr, "bad DA\n"); return 2; }
    n = atoi(argv[3]);
    if (argc >= 5) et = (unsigned short)strtol(argv[4], NULL, 0);
    fd = socket(AF_PACKET, SOCK_RAW, htons(et));
    if (fd < 0) { perror("socket"); return 1; }
    memset(&ifr, 0, sizeof(ifr));
    strncpy(ifr.ifr_name, argv[1], IFNAMSIZ - 1);
    if (ioctl(fd, SIOCGIFINDEX, &ifr) < 0) { perror("SIOCGIFINDEX"); close(fd); return 1; }
    ifidx = ifr.ifr_ifindex;
    if (ioctl(fd, SIOCGIFHWADDR, &ifr) == 0) memcpy(sa, ifr.ifr_hwaddr.sa_data, 6);
    else memset(sa, 0, 6);
    memset(&sll, 0, sizeof(sll));
    sll.sll_family = AF_PACKET;
    sll.sll_ifindex = ifidx;
    sll.sll_halen = 6;
    memcpy(sll.sll_addr, da, 6);
    memset(frame, 0, sizeof(frame));
    memcpy(frame, da, 6);
    memcpy(frame + 6, sa, 6);
    frame[12] = (unsigned char)(et >> 8);
    frame[13] = (unsigned char)(et & 0xff);
    /* harmless IPv4-ish payload (version/ihl, proto 17, dummy ports/len) */
    frame[14] = 0x45; frame[16] = 0x00; frame[17] = 0x3c; frame[22] = 64; frame[23] = 17;
    frame[26] = 0xc0; frame[27] = 0xa8; frame[28] = 0x63; frame[29] = 0x01;
    frame[30] = 0xc0; frame[31] = 0xa8; frame[32] = 0x63; frame[33] = 0x02;
    for (i = 0; i < n; i++) {
        if (sendto(fd, frame, sizeof(frame), 0, (struct sockaddr *)&sll, sizeof(sll)) < 0)
            perror("sendto");
        else sent++;
        usleep(50000);
    }
    printf("bench-unicast-send: if=%s da=%s count=%d sent=%d et=0x%04x\n", argv[1], argv[2], n, sent, et);
    close(fd);
    return sent == n ? 0 : 1;
}