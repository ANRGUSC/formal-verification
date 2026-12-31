#include <stdint.h>
#include "error.c"
void cc2lean_D22(uint8_t has_error,uint8_t has_source,const uint8_t*source,uint8_t*error){
  json_error_t e;
  uint32_t v[3];
  for(int i=0;i<3;i++)v[i]=error[4*i]|(uint32_t)error[4*i+1]<<8|(uint32_t)error[4*i+2]<<16|(uint32_t)error[4*i+3]<<24;
  e.line=(int)v[0];e.column=(int)v[1];e.position=(int)v[2];
  memcpy(e.source,error+12,80);memcpy(e.text,error+92,160);
  jsonp_error_init(has_error?&e:0,has_source?(const char*)source:0);
  v[0]=(uint32_t)e.line;v[1]=(uint32_t)e.column;v[2]=(uint32_t)e.position;
  for(int i=0;i<12;i++)error[i]=(uint8_t)(v[i/4]>>8*(i%4));
  memcpy(error+12,e.source,80);memcpy(error+92,e.text,160);
}
