#include "modbus-data.c"
uint8_t cc2lean_D06(uint32_t n,int32_t idx,uint32_t nb_bits,const uint8_t*src){return modbus_get_byte_from_bits(src,idx,nb_bits);}
