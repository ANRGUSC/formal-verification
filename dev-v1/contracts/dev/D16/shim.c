#include <stdint.h>
#include "sds.c"
#define MAX 8
uint32_t cc2lean_D16(uint32_t argc, uint32_t seplen, const uint8_t *lens, uint8_t *data, const uint8_t *sep, uint8_t *out) {
    sds argv[MAX];
    size_t o = 0;
    cc2lean_reset();
    for (uint32_t i = 0; i < argc; i++) { argv[i] = sdsnewlen(data + o, lens[i]); o += lens[i]; }
    sds r = sdsjoinsds(argv, (int)argc, (const char *)sep, seplen);
    size_t n = sdslen(r);
    for (size_t i = 0; i <= n; i++) out[i] = (uint8_t)r[i];
    o = 0;
    for (uint32_t i = 0; i < argc; i++) for (size_t j = 0; j < sdslen(argv[i]); j++) data[o++] = (uint8_t)argv[i][j];
    return (uint32_t)n;
}
