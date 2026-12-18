import numpy as np

# --- 1. 系数生成模块 ---
def exp_coefficient(N):
    '''生成 1/k! '''
    coefficient = [1.0]
    for k in range(1, N+1):
        coefficient.append(coefficient[-1] / k)
    return coefficient

def sin_coefficient(N):
    '''
    生成 sin(x) 的 Taylor 展开系数
    系数序列: 0, 1, 0, -1/6, 0, 1/120, ...
    '''
    coeffs = []
    fact = exp_coefficient(N)
    for k in range(N+1):
        if k % 2 == 0:
            coeffs.append(0.0)
        else:
            # 符号位: (-1)^((k-1)/2)
            sign = (-1) ** ((k-1)//2)
            coeffs.append(sign * fact[k])
    return coeffs

# --- 2. 矩阵级数求和求解器 ---
def matrix_series_sum(A, coeffs):
    '''
    计算 S_N = sum(ck * A^k)
    '''
    N = len(coeffs)
    n = A.shape[0]
    S = np.zeros((n, n), dtype=complex)
    Ak = np.eye(n, dtype=complex) # A^0
    
    for k in range(N):
        if abs(coeffs[k]) > 1e-20: # 仅计算非零项
            S += coeffs[k] * Ak
        Ak = np.dot(Ak, A) # 递推计算 A^(k+1)
        
    return S

if __name__ == '__main__':
    print("【数值实验 3-2：教材 P110 例 3.6 级数法求解验证】")
    
    # 1. 构造题目矩阵 A
    # A = diag(pi, -pi, [0 1; 0 0])
    A = np.zeros((4, 4))
    A[0, 0] = np.pi
    A[1, 1] = -np.pi
    A[2, 3] = 1.0  # 对应子块 [0 1; 0 0] 中的 1
    
    print("矩阵 A =\n", A)
    
    # 2. 准备级数系数 (取前 50 项足够收敛)
    coeffs = sin_coefficient(50)
    
    # 3. 执行级数求和
    sinA_calc = matrix_series_sum(A, coeffs)
    
    print("\n级数法计算结果 sin(A) =\n", np.real(np.round(sinA_calc, 4)))
    
    # 4. 理论真值 (根据推导)
    # sin(pi)=0, sin(-pi)=0, sin(B)=B
    sinA_theory = np.zeros((4, 4))
    sinA_theory[2, 3] = 1.0
    
    print("\n理论真值 (手算推导) =\n", sinA_theory)
    
    # 5. 误差分析
    # 注意: sin(pi) 在浮点运算中不会精确为0，而是 1e-16 级别
    error = np.linalg.norm(sinA_calc - sinA_theory)
    print(f"\n计算误差 ||Calc - Theory||: {error:.4e}")
    
    if error < 1e-10:
        print("结论：级数求和法精确复现了理论推导结果。")