#include "modbus-tcp.c"
/* Defined in modbus.c and not reached from here. */
int _modbus_receive_msg(modbus_t*c,uint8_t*m,msg_type_t t){__builtin_trap();}
void _modbus_init_common(modbus_t*c){__builtin_trap();}
size_t strlcpy(char*d,const char*s,size_t n){__builtin_trap();}
static uint8_t*rec;static uint32_t calls;static int32_t shutdown_rc,close_rc;
static void record(uint8_t op,int fd,int how){if(calls<2){uint8_t*r=rec+6*calls;r[0]=op;for(int i=0;i<4;i++)r[1+i]=(uint8_t)((uint32_t)fd>>8*i);r[5]=(uint8_t)how;}calls++;}
static int cc2lean_shutdown(int fd,int how){record(1,fd,how);return shutdown_rc;}
static int cc2lean_close(int fd){record(2,fd,0);return close_rc;}
uint32_t cc2lean_D29(int32_t rc_shutdown,int32_t rc_close,uint8_t*ctx,uint8_t*log){
  modbus_t c;int32_t v[5];
  for(int i=0;i<5;i++)v[i]=(int32_t)(ctx[4*i]|(uint32_t)ctx[4*i+1]<<8|(uint32_t)ctx[4*i+2]<<16|(uint32_t)ctx[4*i+3]<<24);
  memset(&c,0,sizeof c);c.slave=v[0];c.s=v[1];c.debug=v[2];c.error_recovery=v[3];c.quirks=v[4];
  rec=log;calls=0;shutdown_rc=rc_shutdown;close_rc=rc_close;
  _modbus_tcp_close(&c);
  v[0]=c.slave;v[1]=c.s;v[2]=c.debug;v[3]=c.error_recovery;v[4]=c.quirks;
  for(int i=0;i<20;i++)ctx[i]=(uint8_t)((uint32_t)v[i/4]>>8*(i%4));
  /* Whatever else the context holds was zero and must still be. */
  if(c.response_timeout.tv_sec||c.response_timeout.tv_usec||c.byte_timeout.tv_sec||c.byte_timeout.tv_usec||
    c.indication_timeout.tv_sec||c.indication_timeout.tv_usec||c.backend||c.backend_data)return 255;
  return calls;
}
