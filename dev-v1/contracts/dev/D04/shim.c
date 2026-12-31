#include "heatshrink_decoder.c"
static uint16_t g16(const uint8_t*p){return (uint16_t)(p[0]|p[1]<<8);}
static void p16(uint8_t*p,uint16_t v){p[0]=(uint8_t)v;p[1]=(uint8_t)(v>>8);}
static union{heatshrink_decoder d;uint8_t raw[sizeof(heatshrink_decoder)+128];}u;
void cc2lean_D04(uint32_t n,uint8_t*f,uint8_t*buf){
  heatshrink_decoder*d=&u.d;
  d->input_size=g16(f);d->input_index=g16(f+2);d->output_count=g16(f+4);d->output_index=g16(f+6);d->head_index=g16(f+8);
  d->state=f[10];d->current_byte=f[11];d->bit_index=f[12];d->window_sz2=f[13];d->lookahead_sz2=f[14];d->input_buffer_size=g16(f+15);
  for(uint32_t i=0;i<n;i++)d->buffers[i]=buf[i];
  heatshrink_decoder_reset(d);
  p16(f,d->input_size);p16(f+2,d->input_index);p16(f+4,d->output_count);p16(f+6,d->output_index);p16(f+8,d->head_index);
  f[10]=d->state;f[11]=d->current_byte;f[12]=d->bit_index;f[13]=d->window_sz2;f[14]=d->lookahead_sz2;p16(f+15,d->input_buffer_size);
  for(uint32_t i=0;i<n;i++)buf[i]=d->buffers[i];
}
