#include <stdint.h>
#include "UsefulBuf.c"
#include "ieee754.c"
#include "qcbor_decode.c"
static void put(uint8_t *p, uint64_t v, int n) { for (int i = 0; i < n; i++) p[i] = (uint8_t)(v >> 8 * i); }
uint32_t cc2lean_D14(uint32_t n, uint8_t skip, int64_t label, uint32_t types, const uint8_t *buf, uint8_t *out) {
    QCBORDecodeContext c;
    uint64_t v = 0;
    for (int i = 0; i < 8; i++) v |= (uint64_t)out[i] << 8 * i;
    QCBORDecode_Init(&c, (UsefulBufC){buf, n}, QCBOR_DECODE_MODE_NORMAL);
    QCBORDecode_EnterMap(&c, NULL);
    for (int i = 0; i < skip; i++) { QCBORItem x; QCBORDecode_VGetNext(&c, &x); }
    int in = QCBORDecode_GetError(&c) == QCBOR_SUCCESS;
    QCBORDecode_GetUInt64ConvertInMapN(&c, label, types, &v);
    put(out, v, 8);
    put(out + 8, in ? UsefulInputBuf_Tell(&c.InBuf) : UINT32_MAX, 4);
    return QCBORDecode_GetError(&c);
}
