#include "fir.h"
#include "hls_stream.h"

void shift_reg(int input, hls::stream<int>& stream) {
    static int delay_lane[NUM_TAPS] = {};
    #pragma HLS ARRAY_PARTITION variable=delay_lane complete dim=1

    for (int i = NUM_TAPS - 1; i > 0; i--) {
        #pragma HLS UNROLL
        delay_lane[i] = delay_lane[i - 1];
    }
    delay_lane[0] = input;

    for (int i = 0; i < NUM_TAPS; i++) {
        #pragma HLS PIPELINE II=1
        stream.write(delay_lane[i]);
    }
}

void multiply_and_accumulate(hls::stream<int>& stream, int *output, int taps[NUM_TAPS]) {
    int result = 0;
    #pragma HLS ARRAY_PARTITION variable=taps complete dim=1
    for (int i = 0; i < NUM_TAPS; i++) {
        #pragma HLS PIPELINE II=1
        result += stream.read() * taps[i];
    }
    *output = result;
}

void fir(int input, int *output, int taps[NUM_TAPS]) {
    #pragma HLS INTERFACE s_axilite port=input bundle=ctrl_bus
    #pragma HLS INTERFACE s_axilite port=output bundle=ctrl_bus
    #pragma HLS INTERFACE s_axilite port=taps bundle=ctrl_bus
    #pragma HLS INTERFACE s_axilite port=return bundle=ctrl_bus

    #pragma HLS DATAFLOW

    hls::stream<int> stream;
    #pragma HLS STREAM variable=stream depth=NUM_TAPS

    shift_reg(input, stream);
    multiply_and_accumulate(stream, output, taps);
}