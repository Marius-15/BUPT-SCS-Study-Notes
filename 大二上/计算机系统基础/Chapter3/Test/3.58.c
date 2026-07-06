#include <stdio.h>

long decode2(long x, long y, long z) {
     y = y -z;
     x = x * y;
     long temp = y;
     temp = temp << 63;
     temp = temp >> 63;
     temp = temp ^ x;
    return temp;
}
int main() {
    long x, y, z;
    scanf("%ld %ld %ld", &x, &y, &z);
    printf("%08x\n",x);
    long result = decode2(x, y, z);
    printf("Result: %ld\n", result);
    printf("%08x\n",result);
    return 0;
}