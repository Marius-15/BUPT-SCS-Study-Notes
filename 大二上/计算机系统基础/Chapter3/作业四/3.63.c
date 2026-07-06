#include<stdio.h>

long switch_prob (long x, long n) {
    long result = x;
    switch (n) {
        case 0:
        case 2:
            return 8 * x;
        case 3:
            return x >> 3;
        case 4:
            x = (x << 4) - x;
        case 5:
            x *= x;
        case 1:
            result = x + 75;
        default:
            result = x + 75;
    }
    return result;
}

int main(){
    long x, n;
    scanf("%ld %ld", &x, &n);
    long result = switch_prob(x, n);
    printf("Result: %ld\n", result);
    return 0;
}