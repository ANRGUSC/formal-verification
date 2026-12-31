#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#define MAX 8
/* Allocator: the arena of support.c. Each block carries the number of the node it belongs to. */
static uint8_t owner, live[MAX];
static uint32_t bad;
static void *a_malloc(size_t n) {
    uint8_t *p = malloc(n + 16);
    p[0] = owner; p[1] = 1;
    live[owner]++;
    return p + 16;
}
static void a_free(void *q) {
    uint8_t *p = (uint8_t *)q - 16;
    if (p[1] == 1) { p[1] = 0; live[p[0]]--; } else bad++;
}
/* memory.c drops macros of these names and then uses the functions as defaults, which the shim replaces. */
#undef malloc
#undef realloc
#undef free
void *malloc(size_t);
void *realloc(void *, size_t);
void free(void *);
#include "memory.c"
#include "utf.c"
#include "value.c"
#include "hashtable.c"
volatile uint32_t hashtable_seed = 1;
void json_object_seed(size_t seed) {}
/* nodes: for each of n nodes its type and the extra references it has. links: for each of m links a container and its member. */
uint32_t cc2lean_D18(uint32_t n, uint32_t m, const uint8_t *nodes, const uint8_t *links, uint8_t *out) {
    json_t *v[MAX];
    uint8_t before[MAX];
    cc2lean_reset();
    json_set_alloc_funcs(a_malloc, a_free);
    bad = 0;
    for (int i = 0; i < MAX; i++) live[i] = 0;
    for (uint32_t i = 0; i < n; i++) {
        owner = (uint8_t)i;
        switch (nodes[2 * i]) {
            case JSON_OBJECT: v[i] = json_object(); break;
            case JSON_ARRAY: v[i] = json_array(); break;
            case JSON_STRING: v[i] = json_stringn_nocheck("s", 1); break;
            case JSON_INTEGER: v[i] = json_integer(7); break;
            case JSON_REAL: v[i] = json_real(1.5); break;
            case JSON_TRUE: v[i] = json_true(); break;
            case JSON_FALSE: v[i] = json_false(); break;
            default: v[i] = json_null();
        }
        for (int k = 0; k < nodes[2 * i + 1]; k++) json_incref(v[i]);
    }
    for (uint32_t i = 0; i < m; i++) {
        json_t *p = v[links[2 * i]], *c = json_incref(v[links[2 * i + 1]]);
        char key = (char)('a' + i);
        owner = links[2 * i]; /* a table entry belongs to the container */
        if (json_is_array(p)) json_array_append_new(p, c);
        else json_object_setn_new_nocheck(p, &key, 1, c);
    }
    for (uint32_t i = 1; i < n; i++) json_decref(v[i]); /* the constructor's reference: only links and extras stay */
    for (uint32_t i = 0; i < n; i++) before[i] = live[i];
    if (n > 0 && nodes[0] < JSON_TRUE) v[0]->refcount = 0; /* as json_decref leaves it */
    json_delete(n > 0 ? v[0] : NULL);
    for (uint32_t i = 0; i < n; i++) {
        uint8_t st = live[i] == before[i] ? 1 : live[i] ? 2 : 0;
        out[2 * i] = st;
        out[2 * i + 1] = st == 1 ? (uint8_t)v[i]->refcount : 0;
    }
    return bad;
}
