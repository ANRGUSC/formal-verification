#include <stdint.h>
#include "utf8proc.c"
void cc2lean_D31(int32_t c,uint8_t*out){const char*s=utf8proc_category_string(c);for(uint32_t i=0;i<3;i++)out[i]=(uint8_t)s[i];}
