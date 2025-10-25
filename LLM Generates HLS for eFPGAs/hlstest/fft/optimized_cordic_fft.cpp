#include <math.h>
#include <hls_stream.h>
#include "fft.h"

// Define a structure to hold complex numbers
struct Complex {
    FFT_DTYPE real;
    FFT_DTYPE imag;
};

// 位反轉函數
unsigned int reverse_bits(unsigned int input) {
    unsigned int reversed = 0;
    for (int i = 0; i < FFT_BITS; i++) {
        reversed <<= 1;
        reversed |= (input & 1);
        input >>= 1;
    }
    return reversed;
}

// 比特反轉置換
void bit_reverse(Complex in[FFT_SIZE], Complex out[FFT_SIZE]) {
    #pragma HLS INLINE off
    Complex buffer[FFT_SIZE];
    #pragma HLS ARRAY_PARTITION variable=buffer complete dim=1

    // Read input into buffer
    for (unsigned int i = 0; i < FFT_SIZE; i++) {
        #pragma HLS PIPELINE II=1
        buffer[i] = in[i];
    }

    // Perform bit-reversal
    for (unsigned int i = 0; i < FFT_SIZE; i++) {
        unsigned int reversed = reverse_bits(i);
        if (i < reversed) {
            Complex temp = buffer[i];
            buffer[i] = buffer[reversed];
            buffer[reversed] = temp;
        }
    }

    // Write output from buffer
    for (unsigned int i = 0; i < FFT_SIZE; i++) {
        #pragma HLS PIPELINE II=1
        out[i] = buffer[i];
    }
}

// 蝶形運算子函數
void butterfly_operation(Complex &upper, Complex &lower, FFT_DTYPE c, FFT_DTYPE s) {
    FFT_DTYPE temp_R = lower.real * c - lower.imag * s;
    FFT_DTYPE temp_I = lower.imag * c + lower.real * s;
    
    lower.real = upper.real - temp_R;
    lower.imag = upper.imag - temp_I;
    
    upper.real = upper.real + temp_R;
    upper.imag = upper.imag + temp_I;
}

// FFT單一階段處理
void fft_stage(Complex in[FFT_SIZE], Complex out[FFT_SIZE], int stage) {
    #pragma HLS INLINE off
    Complex buffer[FFT_SIZE];
    #pragma HLS ARRAY_PARTITION variable=buffer complete dim=1

    // Read input into buffer
    for (int i = 0; i < FFT_SIZE; i++) {
        #pragma HLS PIPELINE II=1
        buffer[i] = in[i];
    }

    int DFTpts = 1 << stage;
    int numBF = DFTpts / 2;
    FFT_DTYPE a = 0.0;
    FFT_DTYPE e = -6.283185307178 / DFTpts;

    for (int j = 0; j < numBF; j++) {
        FFT_DTYPE c = cos(a);
        FFT_DTYPE s = sin(a);
        a = a + e;

        for (int i = j; i < FFT_SIZE; i += DFTpts) {
            #pragma HLS UNROLL factor=2
            int i_lower = i + numBF;
            butterfly_operation(buffer[i], buffer[i_lower], c, s);
        }
    }

    // Write output from buffer
    for (int i = 0; i < FFT_SIZE; i++) {
        #pragma HLS PIPELINE II=1
        out[i] = buffer[i];
    }
}

// 頂層函數 - 這是HLS將優化的主要入口點
void fft_top(FFT_DTYPE X_R[FFT_SIZE], FFT_DTYPE X_I[FFT_SIZE], 
             FFT_DTYPE Y_R[FFT_SIZE], FFT_DTYPE Y_I[FFT_SIZE]) {
    #pragma HLS INTERFACE m_axi port=X_R offset=slave bundle=gmem0
    #pragma HLS INTERFACE m_axi port=X_I offset=slave bundle=gmem1
    #pragma HLS INTERFACE m_axi port=Y_R offset=slave bundle=gmem2
    #pragma HLS INTERFACE m_axi port=Y_I offset=slave bundle=gmem3
    #pragma HLS INTERFACE s_axilite port=return bundle=control

    Complex buffer1[FFT_SIZE], buffer2[FFT_SIZE];
    #pragma HLS ARRAY_PARTITION variable=buffer1 complete dim=1
    #pragma HLS ARRAY_PARTITION variable=buffer2 complete dim=1

    // Load input data into buffer
    for (int i = 0; i < FFT_SIZE; i++) {
        #pragma HLS PIPELINE II=1
        buffer1[i].real = X_R[i];
        buffer1[i].imag = X_I[i];
    }

    // Execute bit-reversal
    bit_reverse(buffer1, buffer2);

    // Execute FFT stages
    for (int stage = 1; stage <= FFT_M; stage++) {
        fft_stage(buffer2, buffer1, stage);
        // Swap buffers for next stage
        if (stage < FFT_M) {
            for (int i = 0; i < FFT_SIZE; i++) {
                #pragma HLS PIPELINE II=1
                buffer2[i] = buffer1[i];
            }
        }
    }

    // Store output data from buffer
    for (int i = 0; i < FFT_SIZE; i++) {
        #pragma HLS PIPELINE II=1
        Y_R[i] = buffer1[i].real;
        Y_I[i] = buffer1[i].imag;
    }
}