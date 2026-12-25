#pragma once
#define M_PI 3.14159265358979323846
float sinf(float);float cosf(float);float tanf(float);float sqrtf(float);float powf(float,float);float floorf(float);float ceilf(float);float fabsf(float);float roundf(float);float expf(float);float logf(float);float hypotf(float,float);float atan2f(float,float);float fmodf(float,float);float ldexpf(float,int);float fminf(float,float);float fmaxf(float,float);
double fabs(double);double floor(double);double round(double);double sqrt(double);double sin(double);double cos(double);double pow(double,double);double exp(double);
#define isnan(x) __builtin_isnan(x)
#define isfinite(x) __builtin_isfinite(x)
float copysignf(float,float);
