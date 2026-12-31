#include <stdlib.h>
#undef free
#define free cc2lean_rec_free
static void cc2lean_rec_free(void*);
#include "modbus-tcp.c"
/* Not reached from here: the first three are in modbus.c. */
int _modbus_receive_msg(modbus_t*c,uint8_t*m,msg_type_t t){__builtin_trap();}
void _modbus_init_common(modbus_t*c){__builtin_trap();}
size_t strlcpy(char*d,const char*s,size_t n){__builtin_trap();}
static int cc2lean_shutdown(int fd,int how){__builtin_trap();}
static int cc2lean_close(int fd){__builtin_trap();}
static modbus_t ctx;static modbus_tcp_pi_t pi;static char node[4],service[4],stray;static uint8_t*count;
/* Freed objects lose their pointers, so a later read through them shows up as a stray free. */
static void cc2lean_rec_free(void*p){
  if(!p)return;
  if(p==node)count[0]++;else if(p==service)count[1]++;
  else if(p==&pi){count[2]++;pi.node=pi.service=&stray;}
  else if(p==&ctx){count[3]++;ctx.backend_data=&stray;}
  else count[4]++;
}
void cc2lean_D27(uint8_t has_backend,uint8_t has_node,uint8_t has_service,uint8_t*frees){
  for(int i=0;i<5;i++)frees[i]=0;
  count=frees;pi.node=has_node?node:0;pi.service=has_service?service:0;ctx.backend_data=has_backend?&pi:0;
  _modbus_tcp_pi_free(&ctx);
}
