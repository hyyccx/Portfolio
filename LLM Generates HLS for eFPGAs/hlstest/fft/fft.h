#ifndef __FFT_H_
#define __FFT_H_

#define FFT_BITS 10        // FFT位元數
#define FFT_SIZE 1024      // FFT大小
#define FFT_SIZE2 (FFT_SIZE >> 1)  // FFT_SIZE/2
#define FFT_M 10           // FFT階段數
#define FFT_DTYPE float    // 數據類型

// 位反轉函數
unsigned int reverse_bits(unsigned int input);

// 位反轉置換函數
void bit_reverse(FFT_DTYPE X_R[FFT_SIZE], FFT_DTYPE X_I[FFT_SIZE]);

// 主FFT函數
void fft(FFT_DTYPE X_R[FFT_SIZE], FFT_DTYPE X_I[FFT_SIZE]);

// 頂層函數
void fft_top(FFT_DTYPE X_R[FFT_SIZE], FFT_DTYPE X_I[FFT_SIZE], 
             FFT_DTYPE Y_R[FFT_SIZE], FFT_DTYPE Y_I[FFT_SIZE]);

#endif