#include <iostream>
#include <math.h>
#include <complex>
#include "fft.h"

// 計算誤差函數
float calculate_error(float actual, float expected) {
    return fabs(actual - expected);
}

// 產生測試信號（正弦波）
void generate_test_signal(FFT_DTYPE X_R[FFT_SIZE], FFT_DTYPE X_I[FFT_SIZE], 
                         int freq1, int freq2) {
    for (int i = 0; i < FFT_SIZE; i++) {
        // 複合信號：兩個正弦波的疊加
        X_R[i] = sin(2 * M_PI * freq1 * i / FFT_SIZE) + 
                 0.5 * sin(2 * M_PI * freq2 * i / FFT_SIZE);
        X_I[i] = 0.0;  // 初始虛部為0
    }
}

// 使用標準庫計算參考FFT結果（用於驗證）
void reference_fft(FFT_DTYPE X_R[FFT_SIZE], FFT_DTYPE X_I[FFT_SIZE],
                   FFT_DTYPE ref_R[FFT_SIZE], FFT_DTYPE ref_I[FFT_SIZE]) {
    std::complex<float> in[FFT_SIZE];
    std::complex<float> out[FFT_SIZE];
    
    // 複製輸入數據
    for (int i = 0; i < FFT_SIZE; i++) {
        in[i] = std::complex<float>(X_R[i], X_I[i]);
    }
    
    // 簡單的DFT實現（用於小規模驗證）
    for (int k = 0; k < FFT_SIZE; k++) {
        out[k] = std::complex<float>(0, 0);
        for (int n = 0; n < FFT_SIZE; n++) {
            float angle = -2 * M_PI * k * n / FFT_SIZE;
            std::complex<float> W(cos(angle), sin(angle));
            out[k] += in[n] * W;
        }
        ref_R[k] = out[k].real();
        ref_I[k] = out[k].imag();
    }
}

int main() {
    FFT_DTYPE X_R[FFT_SIZE];
    FFT_DTYPE X_I[FFT_SIZE];
    FFT_DTYPE Y_R[FFT_SIZE];
    FFT_DTYPE Y_I[FFT_SIZE];
    FFT_DTYPE ref_R[FFT_SIZE];
    FFT_DTYPE ref_I[FFT_SIZE];
    
    int test_passed = 1;
    float max_error = 0.0;
    float error_threshold = 0.1;  // 允許的誤差範圍
    
    std::cout << "=====================================" << std::endl;
    std::cout << "      FFT HLS Testbench 開始         " << std::endl;
    std::cout << "=====================================" << std::endl;
    
    // 測試案例 1: 單一頻率正弦波
    std::cout << "\n測試案例 1: 單一頻率正弦波" << std::endl;
    generate_test_signal(X_R, X_I, 32, 0);  // 32 Hz
    
    // 執行 HLS FFT
    fft_top(X_R, X_I, Y_R, Y_I);
    
    // 檢查結果（在頻率 32 處應該有峰值）
    for (int i = 0; i < FFT_SIZE; i++) {
        float magnitude = sqrt(Y_R[i] * Y_R[i] + Y_I[i] * Y_I[i]);
        if (i == 32) {
            std::cout << "頻率 32 處的幅度: " << magnitude << std::endl;
            if (magnitude < FFT_SIZE/2 * 0.9) {  // 檢查峰值是否足夠高
                test_passed = 0;
                std::cout << "錯誤: 預期峰值不夠高" << std::endl;
            }
        }
    }
    
    // 測試案例 2: 複合信號（兩個頻率）
    std::cout << "\n測試案例 2: 複合信號" << std::endl;
    generate_test_signal(X_R, X_I, 32, 128);  // 32 Hz 和 128 Hz
    
    // 執行 HLS FFT
    fft_top(X_R, X_I, Y_R, Y_I);
    
    // 檢查結果（在頻率 32 和 128 處應該有峰值）
    for (int i = 0; i < FFT_SIZE; i++) {
        float magnitude = sqrt(Y_R[i] * Y_R[i] + Y_I[i] * Y_I[i]);
        if (i == 32 || i == 128) {
            std::cout << "頻率 " << i << " 處的幅度: " << magnitude << std::endl;
            if (magnitude < FFT_SIZE/4 * 0.9) {  // 檢查峰值是否足夠高
                test_passed = 0;
                std::cout << "錯誤: 頻率 " << i << " 處的峰值不夠高" << std::endl;
            }
        }
    }
    
    // 測試案例 3: 脈衝信號
    std::cout << "\n測試案例 3: 脈衝信號" << std::endl;
    // 產生脈衝信號
    for (int i = 0; i < FFT_SIZE; i++) {
        X_R[i] = (i == 0) ? 1.0 : 0.0;
        X_I[i] = 0.0;
    }
    
    // 執行 HLS FFT
    fft_top(X_R, X_I, Y_R, Y_I);
    
    // 脈衝信號的FFT應該是常數
    float avg_magnitude = 0.0;
    for (int i = 0; i < FFT_SIZE; i++) {
        float magnitude = sqrt(Y_R[i] * Y_R[i] + Y_I[i] * Y_I[i]);
        avg_magnitude += magnitude;
    }
    avg_magnitude /= FFT_SIZE;
    
    // 檢查是否所有頻率的幅度都相近
    for (int i = 0; i < FFT_SIZE; i++) {
        float magnitude = sqrt(Y_R[i] * Y_R[i] + Y_I[i] * Y_I[i]);
        float error = fabs(magnitude - avg_magnitude) / avg_magnitude;
        if (error > 0.1) {  // 允許10%的誤差
            test_passed = 0;
            std::cout << "錯誤: 脈衝響應不一致，頻率 " << i << 
                        " 處的誤差為 " << error*100 << "%" << std::endl;
            break;
        }
    }
    
    // 測試案例 4: 與參考實現比較
    std::cout << "\n測試案例 4: 與參考實現比較" << std::endl;
    generate_test_signal(X_R, X_I, 64, 192);
    
    // 複製輸入數據用於參考實現
    FFT_DTYPE X_R_copy[FFT_SIZE], X_I_copy[FFT_SIZE];
    for (int i = 0; i < FFT_SIZE; i++) {
        X_R_copy[i] = X_R[i];
        X_I_copy[i] = X_I[i];
    }
    
    // 執行參考FFT
    reference_fft(X_R_copy, X_I_copy, ref_R, ref_I);
    
    // 執行 HLS FFT
    fft_top(X_R, X_I, Y_R, Y_I);
    
    // 比較結果
    for (int i = 0; i < FFT_SIZE; i++) {
        float error_r = calculate_error(Y_R[i], ref_R[i]);
        float error_i = calculate_error(Y_I[i], ref_I[i]);
        
        if (error_r > max_error) max_error = error_r;
        if (error_i > max_error) max_error = error_i;
        
        if (error_r > error_threshold || error_i > error_threshold) {
            test_passed = 0;
            std::cout << "錯誤: 頻率 " << i << " 處誤差過大 - " 
                     << "實部誤差: " << error_r << ", 虛部誤差: " << error_i << std::endl;
        }
    }
    
    // 輸出測試結果
    std::cout << "\n=====================================" << std::endl;
    std::cout << "              測試結果               " << std::endl;
    std::cout << "=====================================" << std::endl;
    
    if (test_passed) {
        std::cout << "所有測試通過！" << std::endl;
        std::cout << "最大誤差: " << max_error << std::endl;
    } else {
        std::cout << "測試失敗！" << std::endl;
        std::cout << "最大誤差: " << max_error << std::endl;
    }
    
    return test_passed ? 0 : 1;
}