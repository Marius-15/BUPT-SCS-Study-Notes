#include<stdio.h>

long fabc (long * array, long n) {
    int i;
    for (i = 0; i <n; i++) {
        if (array[i] == array[n-i]) {
            array[i] = array[n-i];
        } else {
            array[i] += i;
        }
        if (array[i] > array[n-1]) {
            return i;
        }
    }
    return -1;
}

int main(){
    long arr[] = {1, 2, 3, 4, 5};
    long result = fabc(arr, 4);
    printf("Result: %ld\n", result);
    return 0;
}