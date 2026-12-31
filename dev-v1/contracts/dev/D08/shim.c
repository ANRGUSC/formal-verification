#include "qcbor_decode.c"
#include "UsefulBuf.c"
#include "ieee754.c"
static void put32(uint8_t*p,uint32_t v){for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
static uint32_t calls,a_cxt;static uint8_t bad;
static UsefulBuf cc_alloc(void*cxt,void*mem,size_t size){calls++;a_cxt=(uint32_t)(uintptr_t)cxt;if(mem||size)bad=1;return NULLUsefulBuf;}
static QCBORDecodeContext c;static const uint8_t input[1];
uint32_t cc2lean_D08(uint32_t len,uint32_t cursor,uint8_t error,uint8_t depth,uint8_t has_alloc,uint32_t cxt,uint8_t*out){
  calls=a_cxt=0;bad=0;
  /* The input bytes are never read, only their number matters. */
  QCBORDecode_Init(&c,(UsefulBufC){input,len},QCBOR_DECODE_MODE_NORMAL);
  if(has_alloc)QCBORDecode_SetUpAllocator(&c,cc_alloc,(void*)(uintptr_t)cxt,false);
  c.InBuf.cursor=cursor;c.uLastError=error;c.nesting.pCurrent=&c.nesting.pLevels[depth];
  uint32_t r=(uint32_t)QCBORDecode_Finish(&c);
  put32(out,calls);put32(out+4,a_cxt);out[8]=bad;
  put32(out+9,(uint32_t)c.InBuf.UB.len);put32(out+13,(uint32_t)c.InBuf.cursor);out[17]=c.uLastError;out[18]=(uint8_t)(c.nesting.pCurrent-c.nesting.pLevels);
  return r;
}
