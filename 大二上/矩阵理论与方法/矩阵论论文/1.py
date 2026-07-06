import numpy as np
import copy

def inner_product(x, y): 
    # 定义标准内积
    return np.sum(x * y)

def gram_schmidt(basis): 
    '''
    施密特单位正交化算法
    严格依据教材 P63 施密特正交化公式实现
    '''
    x = copy.copy(basis)
    Len = len(basis)
    y = [x[0]] # 初始化 y1 = x1
    
    # 1. 正交化过程
    for m in range(0, Len - 1): 
        # 计算下一个向量 x_{m+1}
        ym1 = x[m+1]
        for i in range(m+1):
            # 计算投影系数: (x_{m+1}, yi) / (yi, yi)
            li = - inner_product(x[m+1], y[i]) / inner_product(y[i], y[i])
            ym1 = ym1 + li * y[i]
        y.append(ym1)
    
    # 2. 单位化过程
    for m in range(0, Len): 
        y[m] = y[m] / np.sqrt(inner_product(y[m], y[m]))
    return y

if __name__ == '__main__':
    # 【教材 P63 例 1.33 数据录入】
    x1 = np.array([1., 1., 0., 0.])
    x2 = np.array([1., 0., 1., 0.])
    x3 = np.array([-1., 0., 0., 1.])
    x4 = np.array([1., -1., -1., 1.])

    basis = [x1, x2, x3, x4]
    
    # 执行算法
    orthonormal_basis = gram_schmidt(basis)
    
    print('【教材 P63 例 1.33 数值验证结果】')
    print('求得的标准正交基 (e1, e2, e3, e4) 为：')
    for k, vec in enumerate(orthonormal_basis):
        print(f'e{k+1} = {vec}')
        
        