import numpy as np

def term_Ak(k):
    '''
    生成教材例 3.2 中的第 k 项矩阵 A^(k)
    '''
    a11 = 1 / (2**k)
    a12 = np.pi / 3 * (1/4)**k
    a21 = 0
    a22 = 1 / (k * (k + 1))
    return np.array([[a11, a12], 
                     [a21, a22]])

def series_summation(N_terms):
    '''计算前 N 项部分和'''
    S = np.zeros((2, 2))
    for k in range(1, N_terms + 1):
        S += term_Ak(k)
    return S

if __name__ == '__main__':
    print("【数值实验 2-8：教材 P101 例 3.2 矩阵级数收敛性】")
    
    # 1. 理论极限值
    S_theory = np.array([[1.0, np.pi / 9], 
                         [0.0, 1.0]])
    print("理论极限矩阵 S =\n", S_theory)
    
    # 2. 数值求和 (取前 1000 项)
    N = 1000
    S_approx = series_summation(N)
    print(f"\n前 {N} 项部分和 S_{N} =\n", S_approx)
    
    # 3. 误差分析
    error = np.linalg.norm(S_approx - S_theory, 'fro') # F范数
    print(f"\n绝对误差 ||S - S_{N}||_F = {error:.4e}")
    
    # 验证 s22 元素的收敛速度 (裂项级数收敛较慢，误差应约为 1/N)
    print(f"验证 s22 元素: 理论值=1.0, 计算值={S_approx[1,1]:.6f}")
    print(f"预期误差 1/N = {1/N}, 实际误差 {1.0 - S_approx[1,1]:.6f}")
    
    