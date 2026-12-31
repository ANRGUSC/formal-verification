#include "canard.c"
/* One instance built from the input regions with the library's own insertion functions, then polled once. */
typedef union{tx_frame_t f;uint8_t room[sizeof(tx_frame_t)+CANARD_MTU_CAN_FD];}frame_room;
static canard_t self;static canard_subscription_t sub[4];static rx_session_t ses[2];static rx_slot_t slot[2][8];
static tx_transfer_t tr[4];static frame_room frame[4][3];static canard_filter_t filters[8];
static uint8_t*o;static int64_t now;static uint8_t flags,accept[2],live_filters;
enum{TRANSFER=1,FRAME,SESSION,SLOT,FILTERS};
#define O_TR 72
#define O_ORDER 100
#define O_SES 116
#define O_LOG 126
static uint64_t get(const uint8_t*p,int n){uint64_t v=0;for(int i=0;i<n;i++)v|=(uint64_t)p[i]<<8*i;return v;}
static void put(uint8_t*p,uint64_t v,int n){for(int i=0;i<n;i++)p[i]=(uint8_t)(v>>8*i);}
static canard_us_t cb_now(const canard_t*s){if(s!=&self)o[0]=1;return now;}
static bool cb_tx(canard_t*s,void*user,canard_us_t deadline,uint_least8_t i,bool fd,uint32_t can_id,canard_bytes_t d){
  const uint8_t*b=d.data;uint8_t*l=o+O_LOG+17*o[5]++;
  if(s!=&self)o[0]=1;
  l[0]=i;l[1]=(uint8_t)(uintptr_t)user;l[2]=fd;l[3]=(uint8_t)d.size;l[4]=b[0];put(l+5,can_id,4);put(l+9,(uint64_t)deadline,8);
  if(!accept[i])return false;
  accept[i]--;if(b[0]&1)canard_refcount_inc(d);
  return true;
}
static bool cb_filter(canard_t*s,size_t n,const canard_filter_t*f){
  if(s!=&self||f!=filters)o[0]=1;
  o[6]++;o[7]=(uint8_t)n;
  for(size_t i=0;i<n;i++){put(o+8+8*i,f[i].extended_can_id,4);put(o+12+8*i,f[i].extended_mask,4);}
  return flags>>2&1;
}
static void*cb_alloc(canard_mem_t m,size_t n){
  if((uintptr_t)m.context!=FILTERS||live_filters||n!=self.rx.filter_count*sizeof(canard_filter_t)){o[0]=1;return 0;}
  if(!(flags&2))return 0;
  live_filters=1;return filters;
}
static void cb_free(canard_mem_t m,size_t n,void*p){
  switch((uintptr_t)m.context){
    case TRANSFER:for(int t=0;t<4;t++)if(p==&tr[t]&&n==sizeof tr[t]){o[O_TR+7*t]++;return;}break;
    case FRAME:for(int t=0;t<4;t++)for(int j=0;j<3;j++)if(p==&frame[t][j]&&n==sizeof(tx_frame_t)+canard_dlc_to_len[frame[t][j].f.dlc]){o[O_TR+7*t+4+j]+=128;return;}break;
    case SESSION:for(int k=0;k<2;k++)if(p==&ses[k]&&n==sizeof ses[k]){o[O_SES+3*k]++;return;}break;
    case SLOT:for(int k=0;k<2;k++)for(int i=0;i<8;i++)if(p==&slot[k][i]&&n==RX_SLOT_OVERHEAD+5&&!(o[O_SES+3*k+1]>>i&1)){o[O_SES+3*k+1]|=(uint8_t)(1<<i);return;}break;
    case FILTERS:if(p==filters&&live_filters&&n==self.rx.filter_count*sizeof(canard_filter_t)){live_filters=0;return;}break;
  }
  o[0]=1;
}
static void on_message(canard_subscription_t*s,canard_us_t t,canard_prio_t p,uint_least8_t n,uint_least8_t i,canard_payload_t d){__builtin_trap();}
static void order(uint8_t*l,const canard_tree_t*root,size_t field){
  int k=0;for(canard_tree_t*n=cavl2_min((canard_tree_t*)root);n&&k<4;n=cavl2_next_greater(n))l[k++]=(uint8_t)(1+((tx_transfer_t*)ptr_unbias(n,field)-tr));}
void cc2lean_D28(int64_t now_,uint8_t ready,uint8_t node_id,uint8_t filter_count,uint8_t flags_,uint8_t accept0,uint8_t accept1,
  uint32_t nsub,const uint8_t*subs,uint32_t nses,const uint8_t*sessions,uint32_t ntx,const uint8_t*transfers,uint8_t*out){
  static const canard_mem_vtable_t mv={cb_free,cb_alloc};static const canard_subscription_vtable_t sv={on_message};
  static canard_vtable_t vt;
  o=out;now=now_;flags=flags_;accept[0]=accept0;accept[1]=accept1;live_filters=0;
  for(int i=0;i<534;i++)o[i]=0;
  vt.now=cb_now;vt.tx=cb_tx;vt.filter=filter_count?cb_filter:0;
  memset(&self,0,sizeof self);self.vtable=&vt;self.node_id=node_id;self.iface_bitmap=3;self.tx.queue_capacity=100;self.rx.filter_count=filter_count;
  self.mem=(canard_mem_set_t){{&mv,(void*)TRANSFER},{&mv,(void*)FRAME},{&mv,(void*)SESSION},{&mv,(void*)SLOT},{&mv,(void*)FILTERS}};
  for(uint32_t k=0;k<nsub;k++)rx_subscribe(&self,&sub[k],(canard_kind_t)subs[11*k],(uint16_t)get(subs+11*k+1,2),CRC_INITIAL,5,(int64_t)get(subs+11*k+3,8),&sv);
  self.rx.filters_dirty=flags&1;
  for(uint32_t k=0;k<nses;k++){
    const uint8_t*r=sessions+42*k;canard_subscription_t*w=&sub[r[0]];rx_session_t*s=&ses[k];
    memset(s,0,sizeof*s);s->owner=w;s->node_id=r[1];s->last_admission_ts=(int64_t)get(r+2,8);
    for(int i=0;i<8;i++){uint32_t age=(uint32_t)get(r+10+4*i,4);if(age==UINT32_MAX)continue;
      memset(&slot[k][i],0,sizeof slot[k][i]);slot[k][i].extent=5;slot[k][i].start_ts=s->last_admission_ts-age;s->slots[i]=&slot[k][i];}
    cavl2_find_or_insert(&w->sessions,&s->node_id,rx_session_cavl_compare,&s->index,cavl2_trivial_factory);
    enlist_tail(&self.rx.list_session_by_animation,&s->list_animation);
  }
  for(uint32_t t=0;t<ntx;t++){
    const uint8_t*r=transfers+24*t;tx_transfer_t*x=&tr[t];int nf=r[13]>r[14]?r[13]:r[14];
    memset(x,0,sizeof*x);x->user_context=(void*)(uintptr_t)t;x->seqno=t;x->can_id_msb=(uint32_t)get(r,4)&0x3FFFFFu;x->deadline=(int64_t)get(r+4,8);
    x->fd=r[12]&1;x->first_frame_departed=r[12]>>1&1;x->multi_frame=nf>1;x->iface_bitmap=(r[13]!=0)|(r[14]!=0)<<1;
    for(int j=0;j<nf;j++){tx_frame_t*f=&frame[t][j].f;const uint8_t*q=r+15+3*j;
      f->next=j+1<nf?&frame[t][j+1].f:0;f->dlc=q[0]&15;f->data[0]=q[1];f->refcount=(size_t)q[2]+(j>=nf-r[13])+(j>=nf-r[14]);self.tx.queue_size++;}
    for(int i=0;i<2;i++)x->cursor[i]=r[13+i]?&frame[t][nf-r[13+i]].f:0;
    cavl2_find_or_insert(&self.tx.deadline,x,tx_cavl_compare_deadline,&x->index_deadline,cavl2_trivial_factory);
    enlist_tail(&self.tx.agewise,&x->list_agewise);tx_make_pending(&self,x);
  }
  self.tx.seqno=ntx;
  canard_poll(flags&8?&self:0,ready);
  if(live_filters)o[0]=1;
  o[1]=self.rx.filters_dirty;o[2]=(uint8_t)self.err.oom;o[3]=(uint8_t)self.err.tx_expiration;o[4]=(uint8_t)self.tx.queue_size;
  for(uint32_t t=0;t<ntx;t++){
    const uint8_t*r=transfers+24*t;uint8_t*l=o+O_TR+7*t;int nf=r[13]>r[14]?r[13]:r[14];
    if(!l[0]){l[1]=tr[t].first_frame_departed;for(int i=0;i<2;i++)for(const tx_frame_t*f=tr[t].cursor[i];f&&l[2+i]<4;f=f->next)l[2+i]++;}
    for(int j=0;j<nf;j++)l[4+j]=(uint8_t)(l[4+j]+frame[t][j].f.refcount);
  }
  for(int i=0;i<2;i++)order(o+O_ORDER+4*i,self.tx.pending[i],offsetof(tx_transfer_t,index_pending)+(size_t)i*sizeof(canard_tree_t));
  order(o+O_ORDER+8,self.tx.deadline,offsetof(tx_transfer_t,index_deadline));
  int k=0;for(tx_transfer_t*x=LIST_HEAD(self.tx.agewise,tx_transfer_t,list_agewise);x&&k<4;x=LIST_NEXT(x,tx_transfer_t,list_agewise))o[O_ORDER+12+k++]=(uint8_t)(1+(x-tr));
  k=0;for(rx_session_t*s=LIST_HEAD(self.rx.list_session_by_animation,rx_session_t,list_animation);s&&k<2;s=LIST_NEXT(s,rx_session_t,list_animation))o[O_SES+6+k++]=(uint8_t)(1+(s-ses));
  for(uint32_t s=0;s<nses;s++){
    if(!o[O_SES+3*s])for(int i=0;i<8;i++)if(ses[s].slots[i])o[O_SES+3*s+2]|=(uint8_t)(1<<i);
    o[O_SES+8+s]=cavl2_find(sub[sessions[42*s]].sessions,&ses[s].node_id,rx_session_cavl_compare)==&ses[s].index;
  }
}
