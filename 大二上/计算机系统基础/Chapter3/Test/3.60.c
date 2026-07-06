#include <stdio.h>

long_long (long x, int n) {
    long result = 0;
    long mask;
    for(mask = 1; mask != 0; mask = mask << n) {
        result |= (x & mask);
    }
    return result;
}

int main(){
    long x;
    int n;
    scanf("%ld %d", &x, &n);
    long result = long_long(x, n);
    printf("Result: %ld\n", result);
    return 0;
}