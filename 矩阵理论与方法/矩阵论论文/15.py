import numpy as np
from scipy import linalg as la

def verify_svd_example():
    print("【数值实验 4-4：教材 P153 例 4.14 SVD 分解验证】")
    
    # 构造矩阵 A
    A = np.array([[1, 0, 1],
                  [0, 1, 1],
                  [0, 0, 0]], dtype=float)
    
    # 1. 使用 SciPy 标准库进行 SVD
    # A = U S V^H
    U, s, Vh = la.svd(A)
    
    print("\n奇异值 sigma =", np.round(s, 4))
    print("理论奇异值 = [sqrt(3), 1, 0] =", np.round([np.sqrt(3), 1, 0], 4))
    
    print("\n左奇异矩阵 U =\n", np.round(U, 4))
    print("\n右奇异矩阵 V^T =\n", np.round(Vh, 4))
    
    # 2. 验证分解 A = U Sigma V^T
    m, n = A.shape
    Sigma = np.zeros((m, n))
    for i in range(min(m, n)):
        Sigma[i, i] = s[i]
        
    A_recon = np.dot(U, np.dot(Sigma, Vh))
    error = np.linalg.norm(A - A_recon)
    print(f"\n重构误差 ||A - U Sigma V^T||: {error:.4e}")
    
    # 3. 验证 u1, u2 的计算 (对应手算步骤)
    # 取出 V 的前两列作为 v1, v2 (注意 Vh 是 V 的转置)
    v1 = Vh[0, :] # 对应 sigma1
    u1_calc = np.dot(A, v1) / s[0]
    print(f"\n验证公式 u1 = A v1 / sigma1:")
    print(f"计算值: {np.round(u1_calc, 4)}")
    print(f"U矩阵第1列: {np.round(U[:, 0], 4)}")

if __name__ == '__main__':
    verify_svd_example()
    
    