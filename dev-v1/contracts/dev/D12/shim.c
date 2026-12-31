#include <stdint.h>
#include "UsefulBuf.c"
#include "ieee754.c"
#include "qcbor_decode.c"
static void put(uint8_t *p, uint64_t v, int n) { for (int i = 0; i < n; i++) p[i] = (uint8_t)(v >> 8 * i); }
uint32_t cc2lean_D12(uint32_t n, uint8_t skip, uint8_t req, const uint8_t *buf, const uint8_t *label, uint8_t *out) {
    QCBORDecodeContext c;
    uint64_t m = 0, e = 0;
    for (int i = 0; i < 8; i++) { m |= (uint64_t)out[i] << 8 * i; e |= (uint64_t)out[8 + i] << 8 * i; }
    int64_t sm = (int64_t)m, se = (int64_t)e;
    QCBORDecode_Init(&c, (UsefulBufC){buf, n}, QCBOR_DECODE_MODE_NORMAL);
    QCBORDecode_EnterMap(&c, NULL);
    for (int i = 0; i < skip; i++) { QCBORItem x; QCBORDecode_VGetNext(&c, &x); }
    int in = QCBORDecode_GetError(&c) == QCBOR_SUCCESS;
    QCBORDecode_GetDecimalFractionInMapSZ(&c, (const char *)label, req, &sm, &se);
    put(out, (uint64_t)sm, 8);
    put(out + 8, (uint64_t)se, 8);
    put(out + 16, in ? UsefulInputBuf_Tell(&c.InBuf) : UINT32_MAX, 4);
    return QCBORDecode_GetError(&c);
}
