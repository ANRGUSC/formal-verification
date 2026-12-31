#include "utf8proc.c"
uint32_t cc2lean_D23(int32_t errcode,uint8_t*out){const char*s=utf8proc_errmsg(errcode);uint32_t n=0;while(s[n]){out[n]=(uint8_t)s[n];n++;}out[n]=0;return n;}
