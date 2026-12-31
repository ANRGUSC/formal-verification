#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
/* The installed allocator: the arena of support.c, able to fail, that records what it is asked. */
static struct { void *block; uint32_t asked; uint8_t frees, fail, calls; } a; /* calls: 1 for each malloc, 16 for each realloc */
static void *a_malloc(size_t n) { a.calls++; a.asked = (uint32_t)n; return a.fail ? NULL : malloc(n); }
static void a_free(void *p) { a.frees += p == a.block ? 1 : 100; free(p); }
static void *a_realloc(void *p, size_t n) {
    a.calls += 16; a.asked = (uint32_t)n;
    if (a.fail) return NULL;
    if (p) a.frees += p == a.block ? 1 : 100;
    return realloc(p, n);
}
/* memory.c drops macros of these names and then uses the functions as defaults, which the shim replaces. */
#undef malloc
#undef realloc
#undef free
void *malloc(size_t);
void *realloc(void *, size_t);
void free(void *);
#include "memory.c"
uint32_t cc2lean_D19(uint8_t native, uint8_t has_ptr, uint8_t fail, uint32_t old, uint32_t new, const uint8_t *data, uint8_t *out) {
    cc2lean_reset();
    json_set_alloc_funcs2(a_malloc, native ? a_realloc : NULL, a_free);
    a.fail = 0; a.block = NULL;
    uint8_t *p = NULL;
    if (has_ptr) { a.block = p = a_malloc(old); for (uint32_t i = 0; i < old; i++) p[i] = data[i]; }
    a.fail = fail != 0; a.asked = 0; a.frees = 0; a.calls = 0;
    uint8_t *q = jsonp_realloc(p, old, new);
    out[0] = a.frees; out[1] = a.calls;
    for (int i = 0; i < 4; i++) out[2 + i] = (uint8_t)(a.asked >> 8 * i);
    if (p) {
        /* the block the caller owns now: the new one, or the old one if it was kept */
        uint32_t n = q ? (old < new ? old : new) : a.frees ? 0 : old;
        for (uint32_t i = 0; i < n; i++) out[6 + i] = (q ? q : p)[i];
    }
    return q != NULL;
}
