from __future__ import division
import time
import numpy as np  
from scipy import linalg as la 

def verify_plu_solver():
    print("【数值实验 4-1：LU 分解与线性方程组求解】")
    
    # 1. 数据构造 
    N = 1000
    print(f"矩阵维度: {N} x {N}")
    b = np.random.random([N, 1])
    
    # 构造循环矩阵 (Circulant Matrix)
    A = np.zeros([N, N])
    a0 = np.random.random([1, N])
    a1 = np.hstack((a0, a0))
    for k in range(0, N):
        A[k, :] = a1[0, N-k : 2*N-k]
    
    # 2. 方法一：SciPy 的 PLU 分解
    # A = P * L * U
    start_time = time.process_time()
    P, L, U = la.lu(A) 
    
    # 求解 Ax = b  =>  P L U x = b
    # 令 y = U x, z = L y.
    # 步骤: P z = b 
    
    pb = np.dot(P.T, b) # P 是正交阵/置换阵，逆等于转置
    y = la.solve_triangular(L, pb, lower=True)
    x_plu = la.solve_triangular(U, y, lower=False)
    
    time_plu = time.process_time() - start_time
    print(f"PLU 分解耗时: {time_plu:.4f} s")
    
    # 3. 验证分解精度 ||A - PLU||
    err_decomp = np.linalg.norm(A - np.dot(P, np.dot(L, U)))
    print(f"分解误差 ||A - PLU||_F: {err_decomp:.4e}")
    
    # 4. 验证求解精度 ||Ax - b||
    err_sol = np.linalg.norm(np.dot(A, x_plu) - b)
    print(f"求解残差 ||Ax - b||_2: {err_sol:.4e}")
    
    # 5. 对比直接法 (通常也是封装的 LU)
    x0 = np.linalg.solve(A, b)
    print(f"与 Numpy 标准解的差异: {np.linalg.norm(x_plu - x0):.4e}")

if __name__ == '__main__':
    verify_plu_solver()