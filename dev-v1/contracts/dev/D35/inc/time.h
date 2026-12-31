#pragma once
struct timespec{long tv_sec;long tv_nsec;};
int nanosleep(const struct timespec*,struct timespec*);
