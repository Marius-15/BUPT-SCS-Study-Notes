import numpy as np
import matplotlib.pyplot as plt
# 中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']  # 指定默认字体
plt.rcParams['axes.unicode_minus'] = False    

# 仅用于加载数据集、数据预处理、模型评估和对比
from sklearn.datasets import fetch_openml, load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, accuracy_score
from sklearn.linear_model import LinearRegression, LogisticRegression

print("库导入完成。")

# (1) 加载Boston数据集 (用于一元和多元线性回归)
try:
    boston = fetch_openml(name='boston', version=1, as_frame=False, parser='liac-arff')
    print("Boston 数据集加载成功。")
except Exception as e:
    print(f"加载 Boston 数据集失败: {e}")

# (2) 加载乳腺癌数据集 (用于逻辑回归)
bc = load_breast_cancer()
print("乳腺癌数据集加载成功。")

# 以下是一元线性回归的实现

# 提取'RM'特征 (索引为5) 和目标y
rm_feature_index = boston.feature_names.index('RM')
X_simple = boston.data[:, rm_feature_index]
y_simple = boston.target

print("一元线性回归数据维度:")
print(f"特征 (房间数) X 的维度: {X_simple.shape}")
print(f"目标 (房屋均价) y 的维度: {y_simple.shape}")

class MySimpleLinearRegression:
    """一个从零开始实现的一元线性回归模型。"""
    def __init__(self):
        self.w0 = None  # 截距 
        self.w1 = None  # 斜率 

    def fit(self, X, y):
        """使用最小二乘法训练模型。"""
        x_mean = np.mean(X)
        y_mean = np.mean(y)
        self.w1 = np.sum((X - x_mean) * (y - y_mean)) / np.sum((X - x_mean) ** 2)
        self.w0 = y_mean - self.w1 * x_mean

    def predict(self, X):
        """使用训练好的模型进行预测。"""
        if self.w0 is None or self.w1 is None:
            raise Exception("模型尚未训练，请先调用 fit() 方法。")
        return self.w0 + self.w1 * X
    
# 实例化并训练我们自己的模型
my_slr = MySimpleLinearRegression()
my_slr.fit(X_simple, y_simple)
y_simple_pred = my_slr.predict(X_simple)

print(f"\n[我的实现] 模型参数: 截距 w0 = {my_slr.w0:.4f}, 斜率 w1 = {my_slr.w1:.4f}")

# 可视化结果
plt.figure(figsize=(10, 6))
plt.scatter(X_simple, y_simple, c='steelblue', label='实际值')
plt.plot(X_simple, y_simple_pred, color='red', linewidth=2, label='回归线')
plt.title('我的一元线性回归实现', fontsize=16, fontproperties='SimHei')
plt.xlabel('住宅平均房间数 (RM)', fontsize=12, fontproperties='SimHei')
plt.ylabel('房屋均价 (MEDV)', fontsize=12, fontproperties='SimHei')
plt.legend()
plt.grid(True)
plt.show()

# 以下是多元线性回归的实现

X_multi = boston.data
y_multi = boston.target

# 添加截距项（一列1）
intercept_term = np.ones((X_multi.shape[0], 1))
X_multi_b = np.hstack([intercept_term, X_multi])

print("\n多元线性回归数据维度:")
print(f"特征矩阵 X (带截距项) 的维度: {X_multi_b.shape}")

class MyMultipleLinearRegression:
    """一个从零开始实现的多元线性回归模型。"""
    def __init__(self):
        self.weights = None

    def fit(self, X, y):
        """使用正规方程训练模型。X 必须已添加截距项。"""
        self.weights = np.linalg.inv(X.T @ X) @ X.T @ y

    def predict(self, X):
        """使用训练好的模型进行预测。X 必须已添加截距项。"""
        if self.weights is None:
            raise Exception("模型尚未训练，请先调用 fit() 方法。")
        return X @ self.weights

# 实例化并训练我们自己的模型
my_mlr = MyMultipleLinearRegression()
my_mlr.fit(X_multi_b, y_multi)
my_mlr_predictions = my_mlr.predict(X_multi_b)

print(f"\n[我的实现] 截距 w0: {my_mlr.weights[0]:.4f}")
print(f"[我的实现] 其他特征权重 w1, w2, ...: {np.round(my_mlr.weights[1:], 4)}")

# 以下是逻辑回归的实现

# 使用乳腺癌数据集进行二分类预测
X_logistic, y_logistic = load_breast_cancer(return_X_y=True)

# 1. 数据标准化
scaler = StandardScaler()
X_logistic_scaled = scaler.fit_transform(X_logistic)

# 2. 添加截距项
intercept_term_log = np.ones((X_logistic_scaled.shape[0], 1))
X_logistic_b = np.hstack([intercept_term_log, X_logistic_scaled])

# 3. 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X_logistic_b, y_logistic, test_size=0.2, random_state=42)

print("\n逻辑回归数据准备完毕:")
print(f"训练集维度: {X_train.shape}, 测试集维度: {X_test.shape}")

class MyLogisticRegression:
    """一个从零开始实现的逻辑回归模型 (使用梯度下降)。"""
    def __init__(self, learning_rate=0.01, n_iterations=1000):
        self.lr = learning_rate
        self.n_iter = n_iterations
        self.weights = None

    def _sigmoid(self, z):
        return 1 / (1 + np.exp(-z))

    def fit(self, X, y):
        """使用梯度下降法训练模型。"""
        n_samples, n_features = X.shape
        self.weights = np.zeros(n_features)

        for _ in range(self.n_iter):
            linear_model = X @ self.weights
            y_predicted = self._sigmoid(linear_model)
            gradient = (1 / n_samples) * X.T @ (y_predicted - y)
            self.weights -= self.lr * gradient

    def predict(self, X, threshold=0.5):
        """根据概率和阈值进行分类预测。"""
        probabilities = self._sigmoid(X @ self.weights)
        return (probabilities >= threshold).astype(int)
    
# 实例化并训练我们自己的模型
my_log_reg = MyLogisticRegression(learning_rate=0.1, n_iterations=1500)
my_log_reg.fit(X_train, y_train)

# 在测试集上评估
my_log_pred = my_log_reg.predict(X_test)
my_accuracy = accuracy_score(y_test, my_log_pred)
print(f"\n[我的实现] 逻辑回归在测试集上的准确率: {my_accuracy:.4f}")

# 以下是使用 scikit-learn 进行对比

print("\n--- 1. 一元线性回归对比 ---")

# Sklearn 需要一个二维的 X
X_simple_2d = X_simple.reshape(-1, 1)

# 训练 Sklearn 模型
sklearn_slr = LinearRegression()
sklearn_slr.fit(X_simple_2d, y_simple)

# 打印并比较参数
print(f"[我的实现] 截距 w0 = {my_slr.w0:.4f}, 斜率 w1 = {my_slr.w1:.4f}")
print(f"[Sklearn]   截距 w0 = {sklearn_slr.intercept_:.4f}, 斜率 w1 = {sklearn_slr.coef_[0]:.4f}")

# 比较均方误差 (MSE)
my_mse = mean_squared_error(y_simple, y_simple_pred)
sklearn_mse = mean_squared_error(y_simple, sklearn_slr.predict(X_simple_2d))
print(f"\n[我的实现] 均方误差 (MSE): {my_mse:.4f}")
print(f"[Sklearn]   均方误差 (MSE): {sklearn_mse:.4f}")
print("\n结论：结果几乎完全相同。这证明了我们基于最小二乘法公式的实现是正确的。")

print("\n--- 2. 多元线性回归对比 ---")

# 训练 Sklearn 模型 (注意：Sklearn会自动处理截距，所以用原始的X_multi)
sklearn_mlr = LinearRegression()
sklearn_mlr.fit(X_multi, y_multi)
sklearn_mlr_predictions = sklearn_mlr.predict(X_multi)

# 比较参数
print(f"[我的实现] 截距: {my_mlr.weights[0]:.4f}")
print(f"[Sklearn]   截距: {sklearn_mlr.intercept_:.4f}")
print("\n[我的实现] 特征权重:", np.round(my_mlr.weights[1:], 4))
print("[Sklearn]   特征权重:", np.round(sklearn_mlr.coef_, 4))

# 比较均方误差
my_mse_multi = mean_squared_error(y_multi, my_mlr_predictions)
sklearn_mse_multi = mean_squared_error(y_multi, sklearn_mlr_predictions)
print(f"\n[我的实现] 均方误差 (MSE): {my_mse_multi:.4f}")
print(f"[Sklearn]   均方误差 (MSE): {sklearn_mse_multi:.4f}")
print("\n结论：结果再次几乎完全相同，证明了我们基于正规方程的实现是正确的。")

print("\n--- 3. 逻辑回归对比 ---")

# 准备 Sklearn 数据 (不需要手动添加截距项)
X_train_skl = X_train[:, 1:]
X_test_skl = X_test[:, 1:]

# 训练 Sklearn 模型
# solver='liblinear' 是一个小数据集上表现良好的经典求解器
sklearn_log_reg = LogisticRegression(random_state=42, solver='liblinear')
sklearn_log_reg.fit(X_train_skl, y_train)
sklearn_log_pred = sklearn_log_reg.predict(X_test_skl)

# 比较准确率
sklearn_accuracy = accuracy_score(y_test, sklearn_log_pred)
print(f"[我的实现] 准确率: {my_accuracy:.4f}")
print(f"[Sklearn]   准确率: {sklearn_accuracy:.4f}")
print("\n结论：准确率非常接近。")
print("细微差异的可能原因：")
print("优化算法: 我使用了基础的梯度下降，而Sklearn默认使用更高级的优化器(如L-BFGS, liblinear)，收敛更快、更稳定。")
print("正则化: Sklearn的LogisticRegression默认启用L2正则化以防止过拟合，而我的简单实现没有包含正则化项。")
print("收敛标准: 我的实现是固定迭代次数，而Sklearn有更复杂的收敛判断标准。")
print("尽管存在这些差异，我们的基础实现已经能够达到和工业级库函数相媲美的性能。")

