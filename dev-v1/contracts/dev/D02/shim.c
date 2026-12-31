#include <stdint.h>
#include "canard.c"
static void put32(uint8_t*p,uint32_t v){for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));}
static canard_t self;
static union{tx_frame_t f;uint8_t raw[sizeof(tx_frame_t)+64];}fr;
static uint32_t frees,fsize;static uint8_t fok;
static void cc_free(canard_mem_t m,size_t n,void*p){frees++;fsize=(uint32_t)(n-sizeof(tx_frame_t));fok=p==(void*)&fr&&m.context==(void*)&fr;}
static void*cc_alloc(canard_mem_t m,size_t n){return 0;}
static const canard_mem_vtable_t vt={cc_free,cc_alloc};
void cc2lean_D02(uint8_t null,uint8_t dlc,uint32_t refcount,uint32_t queue,uint32_t capacity,uint8_t*payload,uint8_t*out){
  uint32_t size=canard_dlc_to_len[dlc];
  frees=fsize=0;fok=1;
  self.mem.tx_frame.vtable=&vt;self.mem.tx_frame.context=&fr;self.tx.queue_size=queue;self.tx.queue_capacity=capacity;
  fr.f.next=&fr.f;fr.f.refcount=refcount;fr.f.dlc=dlc;
  for(uint32_t i=0;i<size;i++)fr.f.data[i]=payload[i];
  canard_refcount_dec(&self,(canard_bytes_t){.size=size,.data=null?NULL:fr.f.data});
  put32(out,(uint32_t)self.tx.queue_size);put32(out+4,(uint32_t)self.tx.queue_capacity);
  put32(out+8,frees);put32(out+12,fsize);
  /* A freed frame is not read again. */
  put32(out+16,frees?0:(uint32_t)fr.f.refcount);
  out[20]=fok&&(frees||(fr.f.next==&fr.f&&fr.f.dlc==dlc));
  if(!frees)for(uint32_t i=0;i<size;i++)payload[i]=fr.f.data[i];
}
