#include "hls_stream.h"
#include "merge_sort.h"
#define SIZE 64 
typedef int DTYPE; // Define DTYPE as needed

void merge(DTYPE in[SIZE], DTYPE out[SIZE], int left, int middle, int right) {
    #pragma HLS INLINE off
    DTYPE temp[SIZE];
    #pragma HLS ARRAY_PARTITION variable=temp complete dim=1

    int i = left;
    int j = middle + 1;
    int k = left;
    
    while (i <= middle && j <= right) {
        #pragma HLS PIPELINE II=1
        if (in[i] <= in[j]) {
            temp[k++] = in[i++];
        } else {
            temp[k++] = in[j++];
        }
    }
    while (i <= middle) {
        #pragma HLS PIPELINE II=1
        temp[k++] = in[i++];
    }
    while (j <= right) {
        #pragma HLS PIPELINE II=1
        temp[k++] = in[j++];
    }

    for (i = left; i <= right; i++) {
        #pragma HLS PIPELINE II=1
        out[i] = temp[i];
    }
}

void merge_sort(DTYPE A[SIZE]) {
    #pragma HLS INLINE off
    DTYPE temp[SIZE];
    #pragma HLS ARRAY_PARTITION variable=temp complete dim=1

    for (int width = 1; width < SIZE; width *= 2) {
        for (int i = 0; i < SIZE; i += 2 * width) {
            #pragma HLS PIPELINE II=1
            int left = i;
            int middle = i + width - 1;
            int right = i + 2 * width - 1;
            if (middle >= SIZE) middle = SIZE - 1;
            if (right >= SIZE) right = SIZE - 1;
            if (left < right) {
                merge(A, temp, left, middle, right);
            }
        }
        for (int i = 0; i < SIZE; i++) {
            #pragma HLS PIPELINE II=1
            A[i] = temp[i];
        }
    }
}

void merge_sort_top(DTYPE A[SIZE]) {
    #pragma HLS INTERFACE s_axilite port=return bundle=CTRL
    #pragma HLS INTERFACE m_axi depth=64 port=A offset=slave bundle=DATA

    merge_sort(A);
}