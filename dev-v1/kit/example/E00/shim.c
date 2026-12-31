#include <stdint.h>
uint32_t cc2lean_E00(uint32_t n,const uint8_t*buf,uint8_t*out){uint32_t c=0;for(uint32_t i=0;i<n;i++)c+=buf[i]==0;out[0]=n?buf[0]:0;return c;}
