#include<stdio.h>

int main() {
    int rsp[6];
    for(int i = 0; i < 6; i++) {
        scanf("%d", &rsp[i]);
    }
    int r12 = 0;
    int r13 = 0;
    int rbp = 0;
    int eax, rbx;

    for(int r14 = 0; r14 < 6; r14++) {
        eax = rsp[r13] - 1;
        if(eax > 5){
            for(rbx = r14; rbx <= 5;){
                eax = rsp[rbx];
                if(rsp[rbp] != eax){
                    rbx++;
                }
            }
            r13++;
        }
    }
    int rcx = rsp[5];
    int edx = 7;
    while(rcx != r12){
        eax = edx;
        eax = eax - r12;
        r12 = eax;
        r12++;
    }
    int esi = 0;
    rcx = rsp[esi];
    eax = 1;
    //rdx = 
    while(rcx > 1){
        while(eax != rcx){
            edx += 2;
            eax++;
        }
        rsp[(esi*2+0x20)/4] = edx;
        esi +=4;
        if(esi == 0x18){
            break;
        }
        eax = 1;
        //rdx 
    }

}