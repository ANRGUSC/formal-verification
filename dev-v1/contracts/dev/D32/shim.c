#include <errno.h>
#include <stdint.h>
#include <stdio.h>
static int cc2lean_errno;
static uint32_t log_n,log_a,log_b;
#define errno cc2lean_errno
#define ENOTSUP 95
#define fprintf cc2lean_fprintf
/* Stub: counts messages and keeps the two integers of the last one. */
static int cc2lean_fprintf(FILE*f,const char*m,...){va_list v;va_start(v,m);log_a=(uint32_t)va_arg(v,int);log_b=(uint32_t)va_arg(v,int);va_end(v);log_n++;return 0;}
#include "src/modbus-rtu.c"
/* Never called here: other functions of the file refer to them. */
int _modbus_receive_msg(modbus_t*c,uint8_t*m,msg_type_t t){return -1;}
void _modbus_init_common(modbus_t*c){}
void modbus_free(modbus_t*c){}
size_t strlcpy(char*d,const char*s,size_t n){return 0;}
static void put(uint8_t*o,uint32_t v){o[0]=v;o[1]=v>>8;o[2]=v>>16;o[3]=v>>24;}
int32_t cc2lean_D32(int32_t debug,const uint8_t*req,const uint8_t*rsp,int32_t rsp_length,uint8_t*out){
  static modbus_t c;c.debug=debug;log_n=log_a=log_b=0;
  errno=(int)(out[0]|(uint32_t)out[1]<<8|(uint32_t)out[2]<<16|(uint32_t)out[3]<<24);
  int32_t r=_modbus_rtu_pre_check_confirmation(&c,req,rsp,rsp_length);
  put(out,(uint32_t)errno);put(out+4,log_n);put(out+8,log_a);put(out+12,log_b);return r;}
