#include<stdio.h>

int main() {
    for(int i = 0; i < 26; i++) {
        char c;
        scanf(" %c", &c);
        printf("%d", c & 0xf);
    }
    return 0;
}