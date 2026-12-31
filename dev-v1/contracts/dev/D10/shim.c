#include "qcbor_encode.c"
#include "UsefulBuf.c"
#include "ieee754.c"
static QCBOREncodeContext c;
uint8_t cc2lean_D10(uint8_t major,uint8_t*state,uint8_t*types){
  QCBOREncode_Init(&c,NULLUsefulBuf);
  c.uError=state[0];c.nesting.pCurrentNesting=&c.nesting.pArrays[state[1]];
  for(int i=0;i<=QCBOR_MAX_ARRAY_NESTING;i++)c.nesting.pArrays[i].uMajorType=types[i];
  bool r=QCBOREncode_Private_CheckDecreaseNesting(&c,major);
  state[0]=c.uError;state[1]=(uint8_t)(c.nesting.pCurrentNesting-c.nesting.pArrays);
  for(int i=0;i<=QCBOR_MAX_ARRAY_NESTING;i++)types[i]=c.nesting.pArrays[i].uMajorType;
  return r;
}
