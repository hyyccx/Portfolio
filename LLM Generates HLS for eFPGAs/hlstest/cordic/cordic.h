#ifndef CORDIC_H
#define CORDIC_H

#include <iostream>
#include <cmath>

#define NUM_ITERATIONS 6

typedef float  COS_SIN_TYPE;
typedef float   THETA_TYPE;


void cordic(THETA_TYPE theta, COS_SIN_TYPE &s, COS_SIN_TYPE &c);

#endif // CORDIC_H