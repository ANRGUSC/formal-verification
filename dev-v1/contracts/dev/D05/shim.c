#include "qcbor_decode.c"
#include "UsefulBuf.c"
#include "ieee754.c"
static void put32(uint8_t*p,uint32_t v){for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
/* Allocator stub: records its arguments and gives the planned answer. */
static uint32_t calls,a_cxt,a_mem,a_size,r_ptr,r_len;
static UsefulBuf cc_alloc(void*cxt,void*mem,size_t size){calls++;a_cxt=(uint32_t)(uintptr_t)cxt;a_mem=(uint32_t)(uintptr_t)mem;a_size=(uint32_t)size;return (UsefulBuf){(void*)(uintptr_t)r_ptr,r_len};}
void cc2lean_D05(uint32_t cxt,uint32_t mem,uint32_t size,uint32_t rptr,uint32_t rlen,uint8_t*out){
  calls=0;r_ptr=rptr;r_len=rlen;
  const QCBORInternalAllocator a={(void*)(uintptr_t)cxt,cc_alloc};
  UsefulBuf r=StringAllocator_Reallocate(&a,(const void*)(uintptr_t)mem,size);
  put32(out,calls);put32(out+4,a_cxt);put32(out+8,a_mem);put32(out+12,a_size);
  put32(out+16,(uint32_t)(uintptr_t)r.ptr);put32(out+20,(uint32_t)r.len);
}
