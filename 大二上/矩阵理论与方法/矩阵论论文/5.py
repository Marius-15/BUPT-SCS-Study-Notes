import numpy as np

def matrix_norm_system(A, mode):
    '''
    矩阵范数计算体系
    涵盖教材 P86-87 (非算子范数) 与 P90 (从属范数)
    '''
    # --- P90 从属范数 ---
    if mode == 1: # 列和范数
        # 策略：先按列求和，再取最大
        return np.max(np.sum(np.abs(A), axis=0))
    
    if mode == np.inf: # 行和范数
        # 策略：先按行求和，再取最大
        return np.max(np.sum(np.abs(A), axis=1))
        
    if mode == 2: # 谱范数
        # 策略：计算 A^H A 的最大特征值并开方
        # 这是数值代数中计算量最大的范数
        AH_A = np.dot(A.T.conjugate(), A)
        eigvals = np.linalg.eigvals(AH_A)
        return np.sqrt(np.max(np.abs(eigvals)))
    
    # --- P86-87 非算子范数 ---
    if mode == 'F': # Frobenius 范数
        # 策略：所有元素的平方和开根号
        return np.sqrt(np.sum(np.abs(A)**2))
        
    if mode == 'm1': # m1 范数
        return np.sum(np.abs(A))
    
    return None

if __name__ == '__main__':
    print("【数值实验 2-5：不同矩阵范数的数值差异】")
    # 构造一个简单的复矩阵用于测试
    A = np.array([[complex(0, -1), 2, 3], 
                  [1, 0, complex(0, 1)]])
    
    print(f"矩阵 A =\n{A}")
    
    # 1. 验证从属范数
    print(f"列和范数 (||A||_1): {matrix_norm_system(A, 1)}")
    print(f"行和范数 (||A||_inf): {matrix_norm_system(A, np.inf)}")
    print(f"谱范数   (||A||_2): {matrix_norm_system(A, 2)}")
    
    # 2. 验证 F 范数
    print(f"F-范数   (||A||_F): {matrix_norm_system(A, 'F')}")
    
    