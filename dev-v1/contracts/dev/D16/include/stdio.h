/* Only the formatting functions of sds.c need these; the function under contract does not call them. */
#pragma once
#define printf(...) ((void)0)
#define vsnprintf(...) (-1)
