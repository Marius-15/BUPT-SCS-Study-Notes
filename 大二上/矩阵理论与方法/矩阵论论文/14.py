import numpy as np
from scipy import linalg as la

def full_rank_decomposition(A):
    '''
    利用列主元 LU 分解实现满秩分解 A = FG
    A = P L U
    F = P^T * L[:, :r] (取L的前r列，并考虑置换)
    G = U[:r, :]       (取U的前r行)
    '''
    m, n = A.shape
    # 1. 执行 PLU 分解
    P, L, U = la.lu(A)
    
    # 2. 确定秩 r (通过 U 的对角元判定)
    rank = 0
    for i in range(min(m, n)):
        if abs(U[i, i]) > 1e-10:
            rank += 1
            
    print(f"矩阵的秩 r = {rank}")
    
    # 3. 构造 F 和 G
    PL = np.dot(P, L)
    
    F = PL[:, :rank]
    G = U[:rank, :]
    
    return F, G

if __name__ == '__main__':
    print("【数值实验 4-3：教材 P148 例 4.10 满秩分解验证】")
    
    # 构造题目矩阵
    A = np.array([[-1, 0, 1, 2],
                  [1, 2, -1, 1],
                  [2, 2, -2, -1]], dtype=float)
    
    # 执行分解
    F, G = full_rank_decomposition(A)
    
    print("\n矩阵 F (列满秩) =\n", np.round(F, 4))
    print("\n矩阵 G (行满秩) =\n", np.round(G, 4))
    
    # 验证 A = FG
    A_recon = np.dot(F, G)
    error = np.linalg.norm(A - A_recon)
    print(f"\n重构误差 ||A - FG||: {error:.4e}")
    
    