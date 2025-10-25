#include <iostream>
#include <cstdlib>
#include <ctime>
#include "merge_sort.h"

// Function prototype for DUT - 使用正確的函數簽名
void merge_sort(DTYPE A[SIZE]);

// Function to generate random data
void generate_random_data(DTYPE* data, int size) {
    for (int i = 0; i < size; i++) {
        data[i] = rand() % 100;  // Generate random numbers between 0-99
    }
}

// Function to check if array is sorted
bool is_sorted(DTYPE* data, int size) {
    for (int i = 0; i < size - 1; i++) {
        if (data[i] > data[i + 1]) {
            return false;
        }
    }
    return true;
}

// Function to print array
void print_array(DTYPE* data, int size, const char* label) {
    std::cout << label << ": ";
    for (int i = 0; i < size; i++) {
        std::cout << data[i] << " ";
    }
    std::cout << std::endl;
}

int main() {
    srand(time(nullptr));
    
    // Create test data
    DTYPE input_data[SIZE];
    DTYPE working_data[SIZE];
    
    // Generate random test data
    generate_random_data(input_data, SIZE);
    
    // Copy input data to working array
    for (int i = 0; i < SIZE; i++) {
        working_data[i] = input_data[i];
    }
    
    std::cout << "Running merge sort..." << std::endl;
    print_array(input_data, SIZE, "Input array");
    
    // Call DUT - 只傳入一個陣列參數
    merge_sort(working_data);
    
    print_array(working_data, SIZE, "Output array");
    
    // Verify results
    if (is_sorted(working_data, SIZE)) {
        std::cout << "TEST PASSED: Array is sorted correctly!" << std::endl;
        return 0;
    } else {
        std::cout << "TEST FAILED: Array is not sorted correctly!" << std::endl;
        return 1;
    }
}