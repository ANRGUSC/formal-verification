#include "sds.c"
/* out: flags byte, length (4 bytes), allocated size (4 bytes), then the characters and the terminator. */
uint32_t cc2lean_D34(uint8_t type,uint32_t len,uint32_t alloc,uint8_t oom,const uint8_t*data,uint8_t*out){
  static char mem[sizeof(struct sdshdr64)+65];sds s=mem+sizeof(struct sdshdr64);
  cc2lean_reset();if(oom)malloc(4064);
  s[-1]=(char)type;sdssetlen(s,len);sdssetalloc(s,alloc);
  for(uint32_t i=0;i<len;i++)s[i]=(char)data[i];
  s[len]=0;
  sds d=sdsdup(s);if(!d)return 0;
  uint32_t l=(uint32_t)sdslen(d),a=(uint32_t)sdsalloc(d);out[0]=(uint8_t)d[-1];
  for(uint32_t i=0;i<4;i++){out[1+i]=(uint8_t)(l>>8*i);out[5+i]=(uint8_t)(a>>8*i);}
  for(uint32_t i=0;i<=l;i++)out[9+i]=(uint8_t)d[i];
  return 1;}
