#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
static int cc2lean_errno;
#define errno cc2lean_errno
/* C library functions the kit lacks. The first two are not reached. */
static char*cc2lean_strstr(const char*a,const char*b){__builtin_trap();}
static char*cc2lean_strerror(int e){__builtin_trap();}
#define strstr cc2lean_strstr
#define strerror cc2lean_strerror
/* Both get a JSON number only, so the text is all number and base is 10. */
static long long cc2lean_strtoll(const char*s,char**end,int base){
  int neg=*s=='-';uint64_t v=0,max=(uint64_t)INT64_MAX+neg;
  for(s+=neg;*s;s++){uint64_t d=(uint64_t)(*s-'0');if(v>(max-d)/10){errno=ERANGE;v=max;while(*s)s++;break;}v=v*10+d;}
  *end=(char*)s;return (long long)(neg?0-v:v);
}
/* Exact decimal to binary conversion by long division, rounding to nearest, ties to even. */
#define W 48
static void big_mul(uint32_t*a,uint32_t m,uint32_t c){uint64_t t=c;for(int i=0;i<W;i++){t+=(uint64_t)a[i]*m;a[i]=(uint32_t)t;t>>=32;}}
static int big_cmp(const uint32_t*a,const uint32_t*b){for(int i=W-1;i>=0;i--)if(a[i]!=b[i])return a[i]<b[i]?-1:1;return 0;}
static void big_sub(uint32_t*a,const uint32_t*b){uint64_t t=0;for(int i=0;i<W;i++){t=(uint64_t)a[i]-b[i]-(t>>63);a[i]=(uint32_t)t;}}
static double cc2lean_strtod(const char*s,char**end){
  uint32_t num[W],den[W];uint64_t m=0;int neg=*s=='-',digits=0,ten=0,point=0,k=0;
  for(int i=0;i<W;i++)num[i]=den[i]=0;
  den[0]=1;
  for(s+=neg;(*s>='0'&&*s<='9')||*s=='.';s++){
    if(*s=='.'){point=1;continue;}
    big_mul(num,10,(uint32_t)(*s-'0'));if(digits||*s!='0')digits++;ten-=point;}
  if(*s=='e'||*s=='E'){int e=0,down=*++s=='-';if(*s=='-'||*s=='+')s++;
    for(;*s;s++)if(e<100000)e=e*10+(*s-'0');
    ten+=down?-e:e;}
  *end=(char*)s;
  if(digits&&digits+ten>310)m=0x7FF0000000000000u;
  else if(digits&&digits+ten>=-330){
    for(;ten>0;ten--)big_mul(num,10,0);
    for(;ten<0;ten++)big_mul(den,10,0);
    while(big_cmp(num,den)<0){big_mul(num,2,0);k--;}
    for(;;){big_mul(den,2,0);if(big_cmp(num,den)<0)break;k++;}
    big_mul(num,2,0);
    int bits=k>=-1022?53:k+1075;
    if(bits>=0){
      for(int i=0;i<bits;i++){int one=big_cmp(num,den)>=0;m=m*2+(uint64_t)one;if(one)big_sub(num,den);big_mul(num,2,0);}
      int c=big_cmp(num,den);if(c>0||(c==0&&(m&1)))m++;
      if(k>=-1022)m+=(uint64_t)(k+1022)<<52;
      if(m>0x7FF0000000000000u)m=0x7FF0000000000000u;
    }
  }
  if(m==0x7FF0000000000000u)errno=ERANGE;
  m|=(uint64_t)neg<<63;double d;memcpy(&d,&m,8);return d;
}
#define strtoll cc2lean_strtoll
#define strtod cc2lean_strtod
/* memory.c undefines malloc, realloc and free, which check.py renames for the native run, so the kit's versions are wrapped first. */
static uint32_t live;
static void*kit_malloc(size_t n){void*p=malloc(n);live+=p!=0;return p;}
static void*kit_realloc(void*p,size_t n){return realloc(p,n);}
static void kit_free(void*p){live--;free(p);}
#undef malloc
#undef realloc
#undef free
void*malloc(size_t);void*realloc(void*,size_t);void free(void*);
#include "memory.c"
#include "utf.c"
#include "error.c"
#include "strbuffer.c"
#include "strconv.c"
#include "hashtable.c"
#include "value.c"
#include "load.c"
volatile uint32_t hashtable_seed=1;
void json_object_seed(size_t s){__builtin_trap();}
static uint8_t*put(uint8_t*o,uint64_t v,int n){for(int i=0;i<n;i++)*o++=(uint8_t)(v>>8*i);return o;}
static uint8_t*text(uint8_t*o,const char*s,size_t n){*o++=(uint8_t)n;for(size_t i=0;i<n;i++)*o++=(uint8_t)s[i];return o;}
static uint8_t*show(uint8_t*o,json_t*j){
  *o++=(uint8_t)json_typeof(j);
  if(json_is_integer(j))return put(o,(uint64_t)json_integer_value(j),8);
  if(json_is_real(j)){double d=json_real_value(j);uint64_t v;memcpy(&v,&d,8);return put(o,v,8);}
  if(json_is_string(j))return text(o,json_string_value(j),json_string_length(j));
  if(json_is_array(j)){size_t n=json_array_size(j);*o++=(uint8_t)n;for(size_t i=0;i<n;i++)o=show(o,json_array_get(j,i));}
  if(json_is_object(j)){const char*k;size_t len;json_t*v;*o++=(uint8_t)json_object_size(j);
    json_object_keylen_foreach(j,k,len,v){o=text(o,k,len);o=show(o,v);}}
  return o;
}
uint32_t cc2lean_D24(uint32_t n,const uint8_t*input,uint32_t flags,uint8_t has_error,uint8_t*out,uint8_t*error){
  json_error_t e;lex_t lex;buffer_data_t data={(const char*)input,n,0};uint32_t v[3];
  cc2lean_reset();json_set_alloc_funcs2(kit_malloc,kit_realloc,kit_free);live=0;
  memcpy(e.source,error+12,80);memcpy(e.text,error+92,160);
  jsonp_error_init(&e,"<buffer>");
  if(lex_init(&lex,buffer_get,flags,&data))return 2;
  json_t*j=parse_json(&lex,flags,has_error?&e:0);
  lex_close(&lex);
  if(j){show(out,j);json_decref(j);}
  out[255]=(uint8_t)live;
  if(has_error){
    v[0]=(uint32_t)e.line;v[1]=(uint32_t)e.column;v[2]=(uint32_t)e.position;
    for(int i=0;i<12;i++)error[i]=(uint8_t)(v[i/4]>>8*(i%4));
    memcpy(error+12,e.source,80);memcpy(error+92,e.text,160);
  }
  return j!=0;
}
