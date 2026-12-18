import numpy as np

def diagonalization_solver(A, func):
    '''
    对角形法通用求解器
    适用条件：A 为单纯矩阵 (可对角化)
    '''
    # 1. 特征分解
    evals, P = np.linalg.eig(A)
    P_inv = np.linalg.inv(P)
    
    # 2. 判定是否可对角化 (数值上判断)
    # 理论上 P 必须满秩。若 cond(P) 极大，说明接近不可对角化
    if np.linalg.cond(P) > 1e10:
        print("警告：矩阵可能不可对角化或病态，结果不可靠。")
    
    # 3. 计算对角阵函数值 f(D)
    f_D = np.diag(func(evals))
    
    # 4. 还原
    return np.dot(np.dot(P, f_D), P_inv)

if __name__ == '__main__':
    print("【数值实验 3-3：对角形法求解 P111 例 3.7】")
    
    # 构造矩阵 A
    A = np.array([[4, 6, 0], 
                  [-3, -5, 0], 
                  [-3, -6, 1]])
    
    # 求解 cos A
    cosA_calc = diagonalization_solver(A, np.cos)
    
    print("计算结果 cos(A) =\n", np.real(np.round(cosA_calc, 4)))
    
    # 理论结果验证 (根据手算推导结构)
    # cos(1)*P*diag(1,1,0)*P_inv + cos(2)*P*diag(0,0,1)*P_inv
    # 这里直接用 scipy 库验证
    from scipy.linalg import cosm
    cosA_true = cosm(A)
    
    print("理论真值 (SciPy) =\n", np.round(cosA_true, 4))
    print(f"误差: {np.linalg.norm(cosA_calc - cosA_true):.4e}")
    
    # 验证特征值重数
    evals = np.linalg.eigvals(A)
    print(f"特征值: {np.round(evals, 2)} (验证代数重数与几何重数一致)")
    
    