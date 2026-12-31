#include <stdint.h>
#include "UsefulBuf.c"
#include "ieee754.c"
#include "qcbor_decode.c"
static void put(uint8_t *p, uint64_t v, int n) { for (int i = 0; i < n; i++) p[i] = (uint8_t)(v >> 8 * i); }
uint32_t cc2lean_D13(uint32_t n, uint8_t inside, uint8_t skip, const uint8_t *buf, uint8_t *out) {
    QCBORDecodeContext c;
    UsefulBufC s = {&c, 0}; /* a pointer that the function never gives, to see whether it wrote */
    QCBORDecode_Init(&c, (UsefulBufC){buf, n}, QCBOR_DECODE_MODE_NORMAL);
    if (inside == 1) QCBORDecode_EnterArray(&c, NULL);
    if (inside == 2) QCBORDecode_EnterMap(&c, NULL);
    for (int i = 0; i < skip; i++) { QCBORItem x; QCBORDecode_VGetNext(&c, &x); }
    QCBORDecode_GetTextString(&c, &s);
    uint32_t err = QCBORDecode_GetError(&c);
    if (s.ptr != &c) {
        put(out, s.ptr ? 2 : 1, 4);
        put(out + 4, s.ptr ? (size_t)((const uint8_t *)s.ptr - buf) : 0, 4);
        put(out + 8, s.len, 4);
    }
    put(out + 12, err ? UINT32_MAX : UsefulInputBuf_Tell(&c.InBuf), 4);
    return err;
}
