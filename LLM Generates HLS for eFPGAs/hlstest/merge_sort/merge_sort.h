const static int SIZE = 64;  // Changed to match with optimized_merge_sort.cpp
const static int STAGES = 6;  // Updated: log2(64) = 6
typedef int DTYPE;  // Changed from float to int

// 修正函數簽名以匹配 optimized_merge_sort.cpp 中的實際定義
extern void merge_sort(DTYPE A[SIZE]);