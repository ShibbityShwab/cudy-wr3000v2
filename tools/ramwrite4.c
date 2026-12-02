/* SPDX-License-Identifier: GPL-2.0 */
/* ramwrite4.c - write one u32 to a physical address through /dev/mem and print a verified
 * readback.  Bench instrument for the AUTHGATE experiment (clear the CPU0 auth-attack block
 * gate chip+0x501 bit1 while the AP is up).  The historic glibc-static bar0write4 binary
 * SIGILLs on the bench kernel; this source is built musl-static by tools/build-ramwrite4.sh.
 * Fail-closed: prints before/after and exits non-zero on a readback mismatch. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
int main(int argc, char **argv) {
	unsigned long phys, val, page, off;
	volatile uint32_t *p;
	uint32_t before, after;
	int fd;
	void *m;
	if (argc < 3) { fprintf(stderr, "usage: %s <phys> <value>\n", argv[0]); return 2; }
	phys = strtoul(argv[1], 0, 0);
	val  = strtoul(argv[2], 0, 0);
	page = phys & ~0xFFFUL; off = phys - page;
	fd = open("/dev/mem", O_RDWR | O_SYNC);
	if (fd < 0) { perror("open /dev/mem"); return 1; }
	m = mmap(0, 0x1000, PROT_READ | PROT_WRITE, MAP_SHARED, fd, page);
	if (m == MAP_FAILED) { perror("mmap"); close(fd); return 1; }
	p = (volatile uint32_t *)((char *)m + off);
	before = *p;
	*p = (uint32_t)val;
	__sync_synchronize();
	after = *p;
	printf("0x%08lx: 0x%08x -> wrote 0x%08lx -> readback 0x%08x (%s)\n",
	       phys, before, val, after, (after == (uint32_t)val) ? "VERIFY OK" : "MISMATCH");
	munmap(m, 0x1000); close(fd);
	return (after == (uint32_t)val) ? 0 : 1;
}
