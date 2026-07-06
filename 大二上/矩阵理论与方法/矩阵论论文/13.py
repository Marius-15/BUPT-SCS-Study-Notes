import numpy as np
from scipy import linalg as la

def my_qr_schmidt(A):
    n = A.shape[0]
    Q = np.zeros((n, n))
    R = np.zeros((n, n))
    
    # 临时存储正交化后的向量 beta
    Betas = np.zeros((n, n))
    
    for k in range(n):
        # 1. 取出当前列 alpha_k
        beta_k = A[:, k].copy()
        
        # 2. 减去在之前基向量上的投影
        for j in range(k):
            # 计算投影系数: (alpha_k, beta_j) / (beta_j, beta_j)
            # 注意：教材推导中 R 的元素是与单位化后的 q 的内积
            # 这里为了匹配手算过程，先算 beta
            pass 
        # v = alpha_k - sum( (alpha_k, q_j) * q_j )
        v = A[:, k].copy()
        for j in range(k):
            r_jk = np.dot(Q[:, j], A[:, k])
            R[j, k] = r_jk
            v = v - r_jk * Q[:, j]
            
        # 3. 单位化
        norm_v = np.linalg.norm(v)
        R[k, k] = norm_v
        Q[:, k] = v / norm_v
        
    return Q, R

if __name__ == '__main__':
    print("【数值实验 4-2：教材 P143 例 4.6 QR 分解验证】")
    
    # 构造题目矩阵 A
    A = np.array([[1, 2, 2], 
                  [2, 1, 2], 
                  [1, 2, 1]], dtype=float)
    
    # 1. 使用手写 Schmidt 算法求解
    Q_calc, R_calc = my_qr_schmidt(A)
    
    print("计算出的正交矩阵 Q =")
    print(np.round(Q_calc, 4))
    
    print("\n计算出的上三角矩阵 R =")
    print(np.round(R_calc, 4))
    
    # 2. 验证分解准确性 ||A - QR||
    err = np.linalg.norm(A - np.dot(Q_calc, R_calc))
    print(f"\n分解误差 ||A - QR||_F: {err:.4e}")
    
    # 3. 验证正交性 ||Q^T Q - I||
    orth_err = np.linalg.norm(np.dot(Q_calc.T, Q_calc) - np.eye(3))
    print(f"正交性误差: {orth_err:.4e}")
    
    # 4. 验证手算关键值 (例如 r33)
    # 手算 r33 = 1/sqrt(2) ≈ 0.7071
    print(f"\n验证 r33: 计算值={R_calc[2,2]:.4f}, 理论值={1/np.sqrt(2):.4f}")
    
    