#include<stdio.h>

int lower_one_mask(int n) {
    return 1 << n;
}

int main(){
    int n;
    scanf("%d", &n);
    printf("Lower one mask for %d bits: 0x%X\n", n, lower_one_mask(n));
    return 0;
}