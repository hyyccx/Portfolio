#ifndef __FIR_H_
#define __FIR_H_

#define NUM_TAPS 11

// ä¿®æ”¹?‚º??? fir.cpp ä¸??‡´??? int é¡žå??
typedef int DTYPE;

void fir(int input, int *output, int taps[NUM_TAPS]);

#endif