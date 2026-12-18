import numpy as np
from scipy.linalg import expm

class UndeterminedCoeffsSolver:
    '''
    待定系数法求解器
    理论基础：Thm 3.6 Lagrange-Sylvester 插值
    '''
    def __init__(self, A):
        self.A = A
        self.eigenvalues = np.linalg.eigvals(A)
        # 简单起见，本演示假设特征值互异或通过 distinct 处理
        # 实际应用需判断最小多项式
        self.distinct_eigs = np.unique(self.eigenvalues)
        self.m = len(self.distinct_eigs) # 最小多项式次数（假设无非对角块重根）

    def solve_function(self, func_lambda):
        '''
        func_lambda: 目标标量函数 f(x)
        求解 f(A) = c0*I + c1*A + ...
        '''
        # 1. 构建系数矩阵 M (Vandermonde 形式)
        # System: c0 + c1*lam + c2*lam^2 + ... = f(lam)
        M = np.zeros((self.m, self.m), dtype=complex)
        y = np.zeros(self.m, dtype=complex)
        
        for i, lam in enumerate(self.distinct_eigs):
            y[i] = func_lambda(lam)
            for j in range(self.m):
                M[i, j] = lam ** j
        
        # 2. 解线性方程组求 c
        coeffs = np.linalg.solve(M, y)
        
        # 3. 组装矩阵 f(A) = sum(ci * A^i)
        fA = np.zeros_like(self.A, dtype=complex)
        Ak = np.eye(self.A.shape[0], dtype=complex)
        
        for k in range(self.m):
            fA += coeffs[k] * Ak
            Ak = np.dot(Ak, self.A)
            
        return fA, coeffs

if __name__ == '__main__':
    print("【数值实验 3-1：待定系数法 (Sylvester插值) 验证】")
    # 教材 P106 第2题矩阵
    A = np.array([[1, -8], [-2, 1]])
    t = 1.0 # 取 t=1 验证
    
    solver = UndeterminedCoeffsSolver(A)
    
    # 目标函数 f(lambda) = e^(lambda * t)
    f_lambda = lambda x: np.exp(x * t)
    
    # 求解
    fA_calc, coeffs = solver.solve_function(f_lambda)
    
    print(f"特征值: {solver.distinct_eigs}")
    print(f"解得系数 c0, c1: {np.real(coeffs)}")
    print("待定系数法求得 e^A =\n", np.real(fA_calc))
    
    # 验证
    fA_true = expm(A * t)
    print("SciPy 标准库结果 =\n", fA_true)
    print(f"误差: {np.linalg.norm(fA_calc - fA_true):.4e}")
    
    
    