// a in rdi, b in rsi, c in rdx
int func4(int a, int b, int c){
    int m = c;  //m in eax
    int n = m - b;   //n in ecx
    n = (unsigned) n >> 31;
    m = (m + n) >>  1;
    n = m + b;
    if (n <= a){
        m = 0;
        if(n >= a){
            return m;
        } else {
            b = n + 1;
            m = func4(a, b, c);
            return m*2 + 1;
        }
    } else {
        c = n -1;
        m = func4(a, b, c);
        return m*2;
    }
    return m;
}