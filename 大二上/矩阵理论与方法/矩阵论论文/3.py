import numpy as np

# 1. 定义题目中的内积：(A, B) = tr(A^T B)
def trace_inner_product(A, B):
    return np.trace(np.dot(A.T, B))

# 2. 线性空间类 (支持矩阵元素)
class MatrixSpace:
    def __init__(self, basis):
        self.basis = basis # 基向量列表 (每个元素是 2x2 矩阵)
        self.dim = len(basis)

    def value_to_coordinate(self, matrix_val):
        '''
        将 2x2 矩阵转化为基下的坐标
        方法：将所有矩阵拉直为 4x1 向量，构建方程组 Ax = b 求解
        '''
        # 构建基矩阵 B: 列向量为基矩阵拉直后的形式
        B_cols = [b.flatten() for b in self.basis]
        B_mat = np.array(B_cols).T
        
        # 目标向量 b
        target = matrix_val.flatten()
        
        # 求解 (使用最小二乘法以增加鲁棒性)
        coord, _, _, _ = np.linalg.lstsq(B_mat, target, rcond=None)
        return coord

# 3. 线性变换类
class MatrixTransformation:
    def __init__(self, space, trans_func):
        self.space = space
        self.func = trans_func
        self.matrix = self._compute_matrix()

    def _compute_matrix(self):
        mat = np.zeros((self.space.dim, self.space.dim))
        for j in range(self.space.dim):
            # T(Qj)
            input_mat = self.space.basis[j]
            output_mat = self.func(input_mat)
            # 求坐标
            coord = self.space.value_to_coordinate(output_mat)
            mat[:, j] = coord
        return mat

if __name__ == '__main__':
    print("【数值实验：教材 P66 例 1.36 复现】")
    
    # 定义题目给定的 B0
    B0 = np.array([[1, 2], [2, 1]])
    
    # 定义线性变换 T(X) = X * B0
    def transformation_T(X):
        return np.dot(X, B0)
    
    # 定义第一问求出的标准正交基 Q1, Q2, Q3
    Q1 = np.array([[1, 0], [0, 0]])
    Q2 = np.array([[0, 1], [0, 0]])
    Q3 = np.array([[0, 0], [1, 1]]) / np.sqrt(2) # 注意系数
    
    basis_Q = [Q1, Q2, Q3]
    
    # 初始化空间与变换
    space = MatrixSpace(basis_Q)
    mt = MatrixTransformation(space, transformation_T)
    
    # 获取计算出的矩阵 A
    A_computed = mt.matrix
    print("\n程序计算出的矩阵 A (基 Q1,Q2,Q3 下):")
    # 修正浮点数显示，保留整数
    print(np.round(A_computed, 4))
    
    # 验证对称性
    is_symmetric = np.allclose(A_computed, A_computed.T)
    print(f"\n验证 A 是否对称: {is_symmetric}")
    
    # 对角化验证 (第三问)
    eigenvalues, eigenvectors = np.linalg.eigh(A_computed)
    print(f"\n计算 A 的特征值: {np.round(eigenvalues, 4)}")
    print("注：应为 [3, -1, 3] (顺序可能不同)")
    
    # 验证手算结果 A_theory
    A_theory = np.array([[1, 2, 0], 
                         [2, 1, 0], 
                         [0, 0, 3]])
    error = np.linalg.norm(A_computed - A_theory)
    print(f"\n与手算结果误差: {error}")
    
    