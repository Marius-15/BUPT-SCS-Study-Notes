import numpy as np

def vector_norm(x, p=2):
    '''
    向量的 lp 范数计算
    理论依据：教材例 2.2 (lp 范数定义)
    策略：
    1. 若 p=inf，利用 numpy.max 实现，对应极限情况。
    2. 若 1<=p<inf，利用 sum(|xi|^p)^(1/p) 实现。
    '''
    # 确保输入转化为 numpy 数组并展平
    x_arr = np.array(x).flatten()
    
    if p == np.inf: # 无穷范数
        return np.max(np.abs(x_arr))
    else:           # lp 范数 (p >= 1)
        return np.sum(np.abs(x_arr)**p)**(1/p)

if __name__ == '__main__':
    print("【数值实验 2-4：向量范数的性质验证】")
    # 构造测试向量 x = [1, 2, -3]^T
    x_vec = np.array([1, 2, -3])
    
    # 1. 验证 L1 范数 (曼哈顿距离)
    n1 = vector_norm(x_vec, 1)
    print(f"L1 范数 (sum|xi|): {n1}")
    
    # 2. 验证 L2 范数 (欧几里得距离)
    n2 = vector_norm(x_vec, 2)
    print(f"L2 范数 (sqrt(sum xi^2)): {n2}")
    
    # 3. 验证 L_inf 范数 (切比雪夫距离)
    n_inf = vector_norm(x_vec, np.inf)
    print(f"L_inf 范数 (max|xi|): {n_inf}")
    
    # 理论性质验证：对于固定向量，通常有 ||x||_inf <= ||x||_2 <= ||x||_1
    print(f"验证范数不等式关系 (inf <= 2 <= 1): {n_inf <= n2 <= n1}")
    
    