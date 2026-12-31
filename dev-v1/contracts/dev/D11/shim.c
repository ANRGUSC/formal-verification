#include <stdint.h>
#define errno cc2lean_errno
int errno;
#include "modbus-tcp.c"
/* Defined in modbus.c; other functions of the file refer to them, this one does not. */
void _modbus_init_common(modbus_t *ctx) {}
void modbus_free(modbus_t *ctx) {}
size_t strlcpy(char *dest, const char *src, size_t dest_size) { return 0; }
int _modbus_receive_msg(modbus_t *ctx, uint8_t *msg, msg_type_t msg_type) { return -1; }
/* c: slave, s, debug, error_recovery and quirks of the context, 32-bit little-endian each. */
int32_t cc2lean_D11(int32_t msg_length, uint8_t *msg, uint8_t *c) {
    modbus_t x;
    int *f[5] = {&x.slave, &x.s, &x.debug, &x.error_recovery, &x.quirks};
    memset(&x, 0, sizeof x);
    for (int i = 0; i < 5; i++) *f[i] = (int)(c[4 * i] | c[4 * i + 1] << 8 | c[4 * i + 2] << 16 | (uint32_t)c[4 * i + 3] << 24);
    x.backend = &_modbus_tcp_backend;
    int r = _modbus_tcp_check_integrity(&x, msg, msg_length);
    for (int i = 0; i < 20; i++) c[i] = (uint8_t)((uint32_t)*f[i / 4] >> 8 * (i % 4));
    return r;
}
