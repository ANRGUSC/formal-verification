/* The support kit has no math.h. value.c defines the isnan and isinf it needs. */
#pragma once
#define HUGE_VAL __builtin_huge_val()
