#pragma once
typedef unsigned tcflag_t,speed_t;typedef unsigned char cc_t;
struct termios{tcflag_t c_iflag,c_oflag,c_cflag,c_lflag;cc_t c_line,c_cc[32];speed_t c_ispeed,c_ospeed;};
int tcgetattr(int,struct termios*);int tcsetattr(int,int,const struct termios*);int tcflush(int,int);int cfsetispeed(struct termios*,speed_t);int cfsetospeed(struct termios*,speed_t);
enum{B110=3,B300=7,B600=8,B1200=9,B2400=11,B4800=12,B9600=13,B19200=14,B38400=15};
#define VTIME 5
#define VMIN 6
#define INPCK 020
#define ISTRIP 040
#define INLCR 0100
#define IGNCR 0200
#define ICRNL 0400
#define IUCLC 01000
#define IXON 02000
#define IXANY 04000
#define IXOFF 010000
#define OPOST 1
#define ONLCR 4
#define CSIZE 060
#define CS5 0
#define CS6 020
#define CS7 040
#define CS8 060
#define CSTOPB 0100
#define CREAD 0200
#define PARENB 0400
#define PARODD 01000
#define CLOCAL 04000
#define ISIG 1
#define ICANON 2
#define ECHO 010
#define ECHOE 020
#define TCSANOW 0
#define TCIOFLUSH 2
