#include <stdio.h>
#include "fir.h"

int main() {
    // 測試輸入訊號
    int test_input[] = {100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
    int input_size = sizeof(test_input) / sizeof(test_input[0]);
    
    // FIR 濾波器係數 (簡單的低通濾波器)
    int taps[NUM_TAPS] = {10, 20, 30, 40, 50, 60, 50, 40, 30, 20, 10};
    
    // 輸出訊號
    int output;
    
    printf("FIR 濾波器測試開始\n");
    printf("------------------------\n");
    printf("濾波器係數: ");
    for (int i = 0; i < NUM_TAPS; i++) {
        printf("%d ", taps[i]);
    }
    printf("\n\n");
    
    printf("%-10s %-15s\n", "輸入", "輸出");
    printf("------------------------\n");
    
    // 運行 FIR 濾波器並記錄輸出
    for (int i = 0; i < input_size; i++) {
        fir(test_input[i], &output, taps);
        printf("%-10d %-15d\n", test_input[i], output);
    }
    
    printf("------------------------\n");
    printf("FIR 濾波器測試完成\n");
    
    return 0;
}