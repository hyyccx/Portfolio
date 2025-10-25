#include <iostream>
#include <cmath>
#include <cstdlib>
#include "cordic.h"

#define TEST_CASES 10
#define TOLERANCE 0.1

int main() {
    // Define test vectors
    THETA_TYPE theta_test[TEST_CASES] = {0.0, M_PI/6, M_PI/4, M_PI/3, M_PI/2, 2*M_PI/3, 3*M_PI/4, 5*M_PI/6, M_PI, 7*M_PI/4};
    COS_SIN_TYPE s_ref[TEST_CASES], c_ref[TEST_CASES];
    COS_SIN_TYPE s_test[TEST_CASES], c_test[TEST_CASES];

    // Calculate reference values
    for(int i = 0; i < TEST_CASES; i++) {
        s_ref[i] = sin(theta_test[i]);
        c_ref[i] = cos(theta_test[i]);
    }

    // Call the top-level function with test data
    for(int i = 0; i < TEST_CASES; i++) {
        cordic(theta_test[i], s_test[i], c_test[i]);
    }

    // Verify the correctness of the results
    bool pass = true;
    for(int i = 0; i < TEST_CASES; i++) {
        if(fabs(s_test[i] - s_ref[i]) > TOLERANCE || fabs(c_test[i] - c_ref[i]) > TOLERANCE) {
            pass = false;
            std::cout << "Test " << i << " failed! Expected s: " << s_ref[i] << ", c: " << c_ref[i]
                      << ". Got s: " << s_test[i] << ", c: " << c_test[i] << std::endl;
        }
    }

    // Print the comparison results
    if(pass) {
        std::cout << "All tests passed!" << std::endl;
        return 0;
    } else {
        std::cout << "Some tests failed!" << std::endl;
        return 1;
    }
}