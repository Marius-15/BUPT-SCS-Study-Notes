import numpy as np
from scipy.linalg import expm # 引入标准库做基准对比
import copy

def derivative_verification(A, t, dt=1e-5):
    '''
    验证 d/dt(exp(At)) = A * exp(At)
    方法：利用中心差分公式近似求导，与解析解对比
    '''
    # 1. 计算理论导数值: Theoretical = A * e^(At)
    # 使用 scipy.linalg.expm 保证基准值的精确性
    exp_At = expm(A * t)
    derivative_theoretical = np.dot(A, exp_At)
    
    # 2. 计算数值导数值 (中心差分法，精度 O(dt^2))
    # derivative ≈ [e^(A(t+dt)) - e^(A(t-dt))] / (2*dt)
    exp_At_plus = expm(A * (t + dt))
    exp_At_minus = expm(A * (t - dt))
    derivative_numerical = (exp_At_plus - exp_At_minus) / (2 * dt)
    
    return derivative_theoretical, derivative_numerical

if __name__ == '__main__':
    print("【数值实验 2-11：矩阵指数函数导数定理验证】")
    print("验证目标：d/dt(e^At) = A e^At")
    
    # 构造教材 P109 例 3.5 的矩阵 A
    A = np.array([[2, 0, 0], 
                  [1, 1, 1], 
                  [1, -1, 3]])
    t = 1.0 # 在 t=1 处求导
    dt = 1e-6
    
    # 执行验证
    d_theory, d_num = derivative_verification(A, t, dt)
    
    print(f"\n时间点 t = {t}")
    print("1. 理论导数值 A * e^(At) (部分元素):")
    print(np.round(d_theory, 4))
    
    print("\n2. 数值差分近似值 (部分元素):")
    print(np.round(d_num, 4))
    
    # 计算误差 F-范数
    error = np.linalg.norm(d_theory - d_num, 'fro')
    print(f"\n相对误差 ||Diff||_F / ||Theory||_F = {error / np.linalg.norm(d_theory):.4e}")
    
    # 验证交换性: e^(At) * A 是否也相等？
    exp_At = expm(A * t)
    commute_check = np.dot(exp_At, A)
    print(f"\n验证交换性 ||A e^At - e^At A|| = {np.linalg.norm(d_theory - commute_check):.4e}")
    
    print("\n结论：数值实验完美印证了定理 3.10，导数公式成立且 A 与 e^At 可交换。")
    
    