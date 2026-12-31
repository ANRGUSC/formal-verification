#pragma once
struct timeval{long tv_sec;long tv_usec;};
typedef struct{unsigned long fds_bits[1024/(8*sizeof(long))];}fd_set;
#define FD_ZERO(s) memset((s),0,sizeof(fd_set))
#define FD_SET(n,s) ((s)->fds_bits[(n)/(8*sizeof(long))]|=1ul<<((n)%(8*sizeof(long))))
int select(int,fd_set*,fd_set*,fd_set*,struct timeval*);
#define FD_SETSIZE 1024
