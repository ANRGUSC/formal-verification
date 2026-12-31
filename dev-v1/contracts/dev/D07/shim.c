#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
/* Formatting is referenced by other functions of value.c but never reached from json_array_clear. */
#define snprintf cc_snprintf
#define vsnprintf cc_vsnprintf
static int cc_snprintf(char*b,size_t n,const char*f,...){__builtin_trap();}
static int cc_vsnprintf(char*b,size_t n,const char*f,__builtin_va_list a){__builtin_trap();}
#include "value.c"
#include "hashtable.c"
#ifdef malloc
/* The native check renames the allocator by macro and memory.c undoes that, so bind the plain names again. */
#undef malloc
#undef realloc
#undef free
void*malloc(size_t)__asm__("cc2lean_malloc");void*realloc(void*,size_t)__asm__("cc2lean_realloc");void free(void*)__asm__("cc2lean_free");
#endif
#include "memory.c"
#include "utf.c"
/* Seeding is not used: hash tables here stay empty. */
volatile uint32_t hashtable_seed=1;
void json_object_seed(size_t s){}
static void put32(uint8_t*p,uint32_t v){for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
static json_array_t arr;static json_t*table[16];static uint8_t slots[16];
static json_t*make(uint8_t kind){
  switch(kind){
    case JSON_OBJECT:return json_object();
    case JSON_ARRAY:{json_t*a=json_array();json_array_append_new(a,json_integer(7));return a;}
    case JSON_STRING:return json_string_nocheck("x");
    case JSON_INTEGER:return json_integer(7);
    case JSON_REAL:{json_real_t*r=jsonp_malloc(sizeof *r);json_init(&r->json,JSON_REAL);r->value=1.0;return &r->json;}
    case JSON_TRUE:return json_true();
    case JSON_FALSE:return json_false();
    default:return json_null();
  }
}
int32_t cc2lean_D07(uint8_t self,uint32_t rc,uint32_t cap,uint32_t n,const uint8_t*elems,uint8_t*out){
  cc2lean_reset();
  for(uint32_t i=0;i<n;i++){
    uint8_t k=elems[2*i];slots[i]=k<8;
    if(k>7){table[i]=table[k-8];slots[k-8]++;continue;}
    json_t*e=make(k);
    if(elems[2*i+1]!=255)e->refcount=elems[2*i+1];
    table[i]=e;
  }
  arr.json.type=(json_type)(self&7);arr.json.refcount=rc;arr.size=cap;arr.entries=n;arr.table=table;
  int32_t r=json_array_clear(self==8?NULL:&arr.json);
  put32(out,(uint32_t)arr.entries);put32(out+4,(uint32_t)arr.size);put32(out+8,(uint32_t)arr.json.refcount);put32(out+12,cc2lean_frees);
  /* Values that lost their last reference are gone and are not read again. */
  for(uint32_t i=0;i<n;i++){
    uint32_t o=elems[2*i]>7?elems[2*i]-8:i;
    out[16+i]=self==JSON_ARRAY&&elems[2*o+1]==slots[o]?0:(uint8_t)table[i]->refcount;
  }
  return r;
}
