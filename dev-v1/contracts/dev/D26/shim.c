#include "canard.c"
static tx_transfer_t cc2lean_obj;static uint8_t cc2lean_ok,cc2lean_calls,cc2lean_size_ok;
static void*cc2lean_alloc(canard_mem_t m,size_t n){(void)m;cc2lean_calls++;cc2lean_size_ok=n==sizeof cc2lean_obj;return cc2lean_ok?&cc2lean_obj:0;}
static void cc2lean_free(canard_mem_t m,size_t n,void*p){(void)m;(void)n;(void)p;cc2lean_calls=255;}
static void put(uint8_t*o,uint64_t v,int n){for(int i=0;i<n;i++)o[i]=(uint8_t)(v>>8*i);}
uint8_t cc2lean_D26(int64_t deadline,uint32_t can_id,uint8_t fd,uint32_t user,uint64_t seqno,uint64_t oom,uint8_t alloc_ok,uint8_t junk,uint8_t*out){
  static const canard_mem_vtable_t vt={cc2lean_free,cc2lean_alloc};
  static canard_t self,ref;
  memset(&self,junk,sizeof self);self.mem.tx_transfer=(canard_mem_t){&vt,0};self.tx.seqno=seqno;self.err.oom=oom;
  memcpy(&ref,&self,sizeof self);
  memset(&cc2lean_obj,junk,sizeof cc2lean_obj);cc2lean_ok=alloc_ok;cc2lean_calls=0;cc2lean_size_ok=0;
  tx_transfer_t*t=tx_transfer_new(&self,deadline,can_id,fd!=0,(void*)(uintptr_t)user);
  put(out,self.tx.seqno,8);put(out+8,self.err.oom,8);
  self.tx.seqno=seqno;self.err.oom=oom;
  out[16]=memcmp(&self,&ref,sizeof self)==0;out[17]=cc2lean_calls;out[18]=cc2lean_size_ok;
  if(!t)return 0;
  put(out+19,(uint64_t)t->deadline,8);put(out+27,t->seqno,8);put(out+35,t->can_id_msb,4);put(out+39,(uint32_t)(uintptr_t)t->user_context,4);
  out[43]=t->fd;out[44]=t->multi_frame;out[45]=t->iface_bitmap;out[46]=t->first_frame_departed;
  uint8_t clear=t->list_agewise.next==0&&t->list_agewise.prev==0;
  for(int i=0;i<=(int)CANARD_IFACE_COUNT;i++){const canard_tree_t*n=i<(int)CANARD_IFACE_COUNT?&t->index_pending[i]:&t->index_deadline;
    if(n->up||n->lr[0]||n->lr[1]||n->bf)clear=0;}
  FOREACH_IFACE(i)if(t->cursor[i])clear=0;
  out[47]=clear;
  return t==&cc2lean_obj?1:2;
}
