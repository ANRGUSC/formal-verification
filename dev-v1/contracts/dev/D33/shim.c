#include "canard.c"
/* roots: one node number per kind. nodes: 4 bytes each: port-ID low, port-ID high, left child, right child. 255 is no node. */
static canard_subscription_t cc2lean_sub[16];
static canard_tree_t*link_(uint8_t i){return i==255?NULL:&cc2lean_sub[i].index_port_id;}
uint32_t cc2lean_D33(uint8_t node_id,uint8_t dst,uint8_t kind,uint16_t port_id,uint32_t n,const uint8_t*roots,const uint8_t*nodes){
  static canard_t c;static frame_t f;
  for(uint32_t i=0;i<n;i++){canard_subscription_t*s=&cc2lean_sub[i];const uint8_t*p=nodes+4*i;
    s->port_id=(uint16_t)(p[0]|p[1]<<8);s->index_port_id.lr[0]=link_(p[2]);s->index_port_id.lr[1]=link_(p[3]);}
  for(uint32_t k=0;k<CANARD_KIND_COUNT;k++)c.rx.subscriptions[k]=link_(roots[k]);
  c.node_id=node_id;f.dst=dst;f.kind=(canard_kind_t)kind;f.port_id=port_id;
  canard_subscription_t*r=rx_route(&c,&f);
  return r?(uint32_t)(r-cc2lean_sub):0xFFFFFFFFu;}
