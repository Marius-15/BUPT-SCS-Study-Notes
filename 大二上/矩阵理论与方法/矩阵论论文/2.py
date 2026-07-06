import numpy as np
from sympy import Matrix

def verify_jordan(name, matrix_data):
    print(f'\n======== {name} ========')
    A = Matrix(matrix_data)
    
    # 核心函数：A.jordan_form() 返回变换矩阵 P 和 Jordan 形 J
    P, J = A.jordan_form() 
    invP = P.inv()
    
    print('原始矩阵 A =')
    print(np.array(A))
    print('\n计算得到的 Jordan 标准形 J =')
    print(np.array(J))
    print('\n相似变换矩阵 P =')
    print(np.array(P))
    
    # 验证分解的正确性：计算 ||A - PJP^-1||
    reconstructed_A = P * J * invP
    diff = A - reconstructed_A
    print(f'\n验证 A = PJP^-1 误差: {diff.norm()}')

if __name__ == '__main__':
    # 1. 验证教材 P49 例 1.26
    A_126 = [[-1, 1, 0], 
             [-4, 3, 0], 
             [1, 0, 2]]
    verify_jordan("教材 P49 例 1.26", A_126)

    # 2. 验证教材 P49 例 1.27
    A_127 = [[1, 2, 3, 4], 
             [0, 1, 2, 3], 
             [0, 0, 1, 2], 
             [0, 0, 0, 1]]
    verify_jordan("教材 P49 例 1.27", A_127)
    
    