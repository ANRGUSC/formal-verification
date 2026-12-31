#include <errno.h>
#include <stdint.h>
static int cc2lean_errno;
#define errno cc2lean_errno
#include "src/modbus.c"
/* Never called here: another function of the file refers to it. */
void modbus_set_bits_from_bytes(uint8_t*d,int i,unsigned int n,const uint8_t*t){}
static int get(const uint8_t*o){return (int)(o[0]|(uint32_t)o[1]<<8|(uint32_t)o[2]<<16|(uint32_t)o[3]<<24);}
static void put(uint8_t*o,int x){uint32_t v=(uint32_t)x;o[0]=v;o[1]=v>>8;o[2]=v>>16;o[3]=v>>24;}
int32_t cc2lean_D35(uint8_t has_ctx,uint32_t error_recovery,uint8_t*st){
  static modbus_t c;errno=get(st);
  c.slave=get(st+4);c.s=get(st+8);c.debug=get(st+12);c.error_recovery=get(st+16);c.quirks=get(st+20);
  int32_t r=modbus_set_error_recovery(has_ctx?&c:NULL,(modbus_error_recovery_mode)error_recovery);
  put(st,errno);put(st+4,c.slave);put(st+8,c.s);put(st+12,c.debug);put(st+16,c.error_recovery);put(st+20,c.quirks);return r;}
