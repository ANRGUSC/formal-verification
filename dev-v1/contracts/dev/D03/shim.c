#include "qcbor/qcbor_decode.h"
uint8_t cc2lean_D03(uint8_t err){return QCBORDecode_IsNotWellFormedError((QCBORError)err);}
