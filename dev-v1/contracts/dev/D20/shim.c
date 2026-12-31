#include "heatshrink_encoder.c"
/* h: the 17 bytes of the header fields that come before the index pointer, little-endian, in declaration order. */
uint32_t cc2lean_D20(uint8_t *h) {
    heatshrink_encoder e;
    uint16_t *w[5] = {&e.input_size, &e.match_scan_index, &e.match_length, &e.match_pos, &e.outgoing_bits};
    uint8_t *b[7] = {&e.outgoing_bits_count, &e.flags, &e.state, &e.current_byte, &e.bit_index, &e.window_sz2, &e.lookahead_sz2};
    for (int i = 0; i < 5; i++) *w[i] = (uint16_t)(h[2 * i] | h[2 * i + 1] << 8);
    for (int i = 0; i < 7; i++) *b[i] = h[10 + i];
    e.search_index = 0;
    uint32_t r = get_input_buffer_size(&e);
    for (int i = 0; i < 5; i++) { h[2 * i] = (uint8_t)*w[i]; h[2 * i + 1] = (uint8_t)(*w[i] >> 8); }
    for (int i = 0; i < 7; i++) h[10 + i] = *b[i];
    return r;
}
