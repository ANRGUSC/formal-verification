#include "tinflate.c"
#include "adler32.c"
#include "crc32.c"
static uint32_t get32(const uint8_t*p){uint32_t v=0;for(int i=3;i>=0;i--)v=v<<8|p[i];return v;}
static void put32(uint8_t*p,uint32_t v){for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
#define PTR(x) ((void*)(uintptr_t)(x))
#define NUM(x) ((uint32_t)(uintptr_t)(x))
static struct uzlib_uncomp d;
void cc2lean_D09(uint32_t dict,uint32_t dict_len,uint8_t*s){
  d.bitcount=get32(s);d.btype=(int)get32(s+4);d.bfinal=(int)get32(s+8);d.curlen=get32(s+12);d.dict_ring=PTR(get32(s+16));d.dict_size=get32(s+20);d.dict_idx=get32(s+24);
  d.tag=get32(s+28);d.checksum=get32(s+32);d.lzOff=(int)get32(s+36);
  d.source=PTR(get32(s+40));d.source_limit=PTR(get32(s+44));d.dest_start=PTR(get32(s+48));d.dest=PTR(get32(s+52));d.dest_limit=PTR(get32(s+56));
  d.eof=s[60];d.checksum_type=(char)s[61];
  uzlib_uncompress_init(&d,PTR(dict),dict_len);
  put32(s,d.bitcount);put32(s+4,(uint32_t)d.btype);put32(s+8,(uint32_t)d.bfinal);put32(s+12,d.curlen);put32(s+16,NUM(d.dict_ring));put32(s+20,d.dict_size);put32(s+24,d.dict_idx);
  put32(s+28,d.tag);put32(s+32,d.checksum);put32(s+36,(uint32_t)d.lzOff);
  put32(s+40,NUM(d.source));put32(s+44,NUM(d.source_limit));put32(s+48,NUM(d.dest_start));put32(s+52,NUM(d.dest));put32(s+56,NUM(d.dest_limit));
  s[60]=d.eof;s[61]=(uint8_t)d.checksum_type;
}
