import numpy as np
from scipy import linalg as la

def my_pinv_full_rank(A):
    '''
    利用满秩分解 A=FG 求 A+
    A+ = G^H (G G^H)^-1 (F^H F)^-1 F^H
    使用 scipy 的 LU 分解获取 F, G
    '''
    rows, cols = A.shape
    P, L, U = la.lu(A)
    
    # 确定秩 
    rank = np.sum(np.abs(np.diag(U)) > 1e-10)
    
    # 构造 F, G 
    # F = P^T L[:, :rank]
    # G = U[:rank, :]
    F = np.dot(P.T, L[:, :rank])
    G = U[:rank, :]
    
    # 计算公式项
    G_H = G.conj().T
    F_H = F.conj().T
    
    inv_GGH = np.linalg.inv(np.dot(G, G_H))
    inv_FHF = np.linalg.inv(np.dot(F_H, F))
    
    # 逐步相乘
    term1 = np.dot(G_H, inv_GGH)
    term2 = np.dot(inv_FHF, F_H)
    
    return np.dot(term1, term2)

def my_pinv_svd(A):
    '''
    利用 SVD 分解求 A+
    A+ = V Sigma^+ U^H
    '''
    U, s, Vh = la.svd(A)
    
    # 构造 Sigma^+
    m, n = A.shape
    S_inv = np.zeros((n, m)) 
    for i in range(len(s)):
        if s[i] > 1e-10:
            S_inv[i, i] = 1.0 / s[i]
            
    return np.dot(Vh.conj().T, np.dot(S_inv, U.conj().T))

if __name__ == '__main__':
    print("【数值实验 4-5：教材例 6.10 广义逆求解】")
    
    # 1. 定义矩阵 A 和向量 b
    A = np.array([[-1, 2, 1],
                  [1, 0, 1],
                  [0, -2, -2],
                  [3, 2, 5]], dtype=float)
    
    b = np.array([[1], [0], [-1], [1]], dtype=float)
    print("矩阵 A =\n", A)
    print("向量 b =\n", b.T)
    # 2. 计算广义逆 A+
    pinv_fr = my_pinv_full_rank(A)
    pinv_svd = my_pinv_svd(A)
    pinv_np = np.linalg.pinv(A) # Numpy 标准库
    print("\n[方法对比] 满秩分解法求得 A+ (部分):\n", np.round(pinv_fr, 4))
    print("[方法对比] SVD 分解法求得 A+ (部分):\n", np.round(pinv_svd, 4))
    err_fr = np.linalg.norm(pinv_fr - pinv_np)
    err_svd = np.linalg.norm(pinv_svd - pinv_np)
    print(f"满秩分解法误差: {err_fr:.4e}")
    print(f"SVD 分解法误差: {err_svd:.4e}")
    # 3. 求解例题第二问
    # 判别有解性: 验证 AA+b = b
    # A_plus 用我们算的 pinv_fr
    proj_b = np.dot(A, np.dot(pinv_fr, b))
    print("\n[有解性判定]")
    print("b =", b.flatten())
    print("A A+ b =", np.round(proj_b.flatten(), 4))
    consistency_err = np.linalg.norm(proj_b - b)
    if consistency_err < 1e-10:
        print(f"误差 {consistency_err:.4e} < 容差，方程组【有解】（相容）。")
    else:
        print(f"误差 {consistency_err:.4e}，方程组【无解】，求最小二乘解。")
    # 4. 求极小范数解 x0 = A+ b
    x0 = np.dot(pinv_fr, b)
    print("\n[极小范数解 x0]")
    # 转化为分数形式展示更好对比
    # 手算推导 x0 = 1/6 * [-1, 2, 1]^T
    print("计算结果 x0 =", np.round(x0.flatten(), 4))
    theory_x0 = np.array([[-1/6], [2/6], [1/6]])
    print("理论真值 x0 = [-0.1667, 0.3333, 0.1667]")
    
    print(f"解的误差: {np.linalg.norm(x0 - theory_x0):.4e}")
    
    