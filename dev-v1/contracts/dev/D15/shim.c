#include <stddef.h>
#include <stdint.h>
#define errno cc2lean_errno
int errno;
/* The peer. send() records the request and gives the scripted result. select() reports data while the script has bytes left,
   and then a timeout, or end of file if the peer has closed (1), or a failing recv() (2). recv() hands out at most `chunk` bytes at a time. */
static struct { const uint8_t *rx; uint32_t left, chunk, got, err; int sent, closed; uint8_t *tx; uint32_t sends; } io;
#define CC2LEAN_IO
#include <posix.h>
static ssize_t send(int s, const void *b, size_t n, int f) {
    for (size_t i = 0; i < n && i < 12; i++) io.tx[i] = ((const uint8_t *)b)[i];
    io.sends++;
    if (io.sent < 0) errno = (int)io.err;
    return io.sent;
}
static int select(int n, fd_set *r, fd_set *w, fd_set *e, struct timeval *t) { return io.left || io.closed; }
static ssize_t recv(int s, void *b, size_t n, int f) {
    if (!io.left && io.closed == 2) { errno = (int)io.err; return -1; }
    if (n > io.left) n = io.left;
    if (n > io.chunk) n = io.chunk;
    for (size_t i = 0; i < n; i++) ((uint8_t *)b)[i] = io.rx[i];
    io.rx += n; io.left -= n; io.got += n;
    return (ssize_t)n;
}
#include "modbus.c"
#include "modbus-tcp.c"
/* Defined in modbus-data.c; only modbus_reply refers to it. */
void modbus_set_bits_from_bytes(uint8_t *dest, int idx, unsigned int nb_bits, const uint8_t *tab_byte) {}
static void put(uint8_t *p, uint32_t v, int n) { for (int i = 0; i < n; i++) p[i] = (uint8_t)(v >> 8 * i); }
int32_t cc2lean_D15(uint8_t no_ctx, uint8_t no_dest, int32_t addr, int32_t nb, uint8_t slave, uint16_t tid, int32_t sent, uint32_t err,
                    uint8_t closed, uint32_t chunk, uint8_t debug, uint32_t n, const uint8_t *rx, uint8_t *dest, uint8_t *out) {
    modbus_t c;
    modbus_tcp_t t;
    uint16_t d[MODBUS_MAX_READ_REGISTERS];
    memset(&c, 0, sizeof c);
    memset(&t, 0, sizeof t);
    c.slave = slave; c.s = 3; c.debug = debug; c.backend = &_modbus_tcp_backend; c.backend_data = &t; t.t_id = tid;
    c.response_timeout.tv_usec = _RESPONSE_TIMEOUT; c.byte_timeout.tv_usec = _BYTE_TIMEOUT;
    io.rx = rx; io.left = n; io.chunk = chunk; io.got = 0; io.err = err; io.sent = sent; io.closed = closed; io.tx = out + 4; io.sends = 0;
    for (int i = 0; i < MODBUS_MAX_READ_REGISTERS; i++) d[i] = (uint16_t)(dest[2 * i] | dest[2 * i + 1] << 8);
    errno = 0;
    int r = modbus_read_input_registers(no_ctx ? NULL : &c, addr, nb, no_dest ? NULL : d);
    for (int i = 0; i < MODBUS_MAX_READ_REGISTERS; i++) put(dest + 2 * i, d[i], 2);
    put(out, (uint32_t)errno, 4); put(out + 16, t.t_id, 2); put(out + 18, io.got, 4); out[22] = (uint8_t)io.sends;
    return r;
}
