#include <stdint.h>
#include <stdlib.h>
/* memory.c undefines malloc, realloc and free, which check.py renames for the native run, so the kit's versions are wrapped first. */
static void*kit_malloc(size_t n){return malloc(n);}
static void*kit_realloc(void*p,size_t n){return realloc(p,n);}
#undef malloc
#undef realloc
#undef free
void*malloc(size_t);void*realloc(void*,size_t);void free(void*);
#include "memory.c"
#include "utf.c"
#include "hashtable.c"
#include "value.c"
volatile uint32_t hashtable_seed=1;
void json_object_seed(size_t s){__builtin_trap();}
static json_t*val[8];static uint8_t freed[8];static uint32_t frees;
static void drop(void*p){frees++;for(int i=0;i<8;i++)if(val[i]==p)freed[i]++;}
static json_t*make(uint8_t kind){
  json_real_t*r;
  switch(kind){
    case JSON_OBJECT:return json_object();
    case JSON_ARRAY:return json_array();
    case JSON_STRING:return json_stringn_nocheck("s",1);
    case JSON_INTEGER:return json_integer(7);
    case JSON_REAL:r=jsonp_malloc(sizeof*r);json_init(&r->json,JSON_REAL);r->value=0;return &r->json;
    case JSON_TRUE:return json_true();
    case JSON_FALSE:return json_false();
    default:return json_null();
  }
}
/* A value is 8 bytes: kind, two children, freed (output), reference count. */
uint32_t cc2lean_D21(uint32_t m,uint8_t*values,uint32_t n,const uint8_t*items){
  static const char key[2]={'a','b'};
  cc2lean_reset();json_set_alloc_funcs2(kit_malloc,kit_realloc,drop);
  for(uint32_t i=0;i<8;i++)val[i]=0;
  for(uint32_t i=0;i<m;i++)val[i]=make(values[8*i]);
  for(uint32_t i=0;i<m;i++)for(int j=0;j<2;j++){uint8_t c=values[8*i+1+j];if(c==255)continue;
    if(values[8*i]==JSON_ARRAY)json_array_append_new(val[i],val[c]);else json_object_setn_new_nocheck(val[i],&key[j],1,val[c]);}
  json_t*a=json_array();
  for(uint32_t i=0;i<n;i++)json_array_append_new(a,val[items[i]]);
  for(uint32_t i=0;i<m;i++)if(values[8*i]<JSON_TRUE){const uint8_t*r=values+8*i+4;
    val[i]->refcount=r[0]|(uint32_t)r[1]<<8|(uint32_t)r[2]<<16|(uint32_t)r[3]<<24;}
  for(int i=0;i<8;i++)freed[i]=0;
  frees=0;
  json_delete_array(json_to_array(a));
  for(uint32_t i=0;i<m;i++){values[8*i+3]=freed[i];uint32_t r=(uint32_t)val[i]->refcount;for(int j=0;j<4;j++)values[8*i+4+j]=(uint8_t)(r>>8*j);}
  return frees;
}
