import numpy as np
import pandas as pd
from collections import Counter

# (1) 加载数据
# 我们直接从sklearn.datasets中加载数据
from sklearn.datasets import load_breast_cancer
cancer = load_breast_cancer()
X, y = cancer.data, cancer.target

# (2) 数据标准化
# 对于KNN、逻辑回归等算法，特征标准化非常重要
# 公式: z = (x - u) / s，其中u是均值，s是标准差
X = (X - np.mean(X, axis=0)) / np.std(X, axis=0)

# (3) 手动拆分训练集和测试集
def train_test_split_manual(X, y, test_size=0.2, random_state=None):
    if random_state:
        np.random.seed(random_state)
    
    # 随机打乱索引
    indices = np.arange(X.shape[0])
    np.random.shuffle(indices)
    
    # 计算测试集大小并分割
    test_set_size = int(X.shape[0] * test_size)
    test_indices = indices[:test_set_size]
    train_indices = indices[test_set_size:]
    
    return X[train_indices], X[test_indices], y[train_indices], y[test_indices]

# 使用固定的随机种子以保证结果可复现
X_train, X_test, y_train, y_test = train_test_split_manual(X, y, test_size=0.2, random_state=42)

print(f"数据集总览:")
print(f"特征数量: {X.shape[1]}")
print(f"训练集大小: {X_train.shape[0]} 样本")
print(f"测试集大小: {X_test.shape[0]} 样本")
print("-" * 30)

# (4) 定义一个通用的准确率计算函数
def accuracy_score(y_true, y_pred):
    accuracy = np.sum(y_true == y_pred) / len(y_true)
    return accuracy

# 算法一：KNN实现
# 计算两点之间的欧氏距离
def euclidean_distance(x1, x2):
    return np.sqrt(np.sum((x1 - x2)**2))

class KNN:
    def __init__(self, k=3):
        self.k = k

    def fit(self, X_train, y_train):
        self.X_train = X_train
        self.y_train = y_train

    def predict(self, X_test):
        # 遍历测试集中的每个样本来进行预测
        predictions = [self._predict(x) for x in X_test]
        return np.array(predictions)

    def _predict(self, x):
        # 1. 计算当前测试样本x与所有训练样本的距离
        distances = [euclidean_distance(x, x_train) for x_train in self.X_train]
        
        # 2. 找到距离最近的k个邻居的索引
        k_indices = np.argsort(distances)[:self.k]
        
        # 3. 提取这k个邻居的标签
        k_nearest_labels = [self.y_train[i] for i in k_indices]
        
        # 4. 投票，返回出现次数最多的标签作为预测结果
        most_common = Counter(k_nearest_labels).most_common(1)
        return most_common[0][0]

# --- 演示与对比 ---
print("\n算法一：K-近邻 (KNN)")
k = 5

# 手动实现的KNN
my_knn = KNN(k=k)
my_knn.fit(X_train, y_train)
my_knn_predictions = my_knn.predict(X_test)
my_knn_accuracy = accuracy_score(y_test, my_knn_predictions)
print(f"手动实现的KNN (k={k}) 准确率: {my_knn_accuracy:.4f}")

# Scikit-learn的KNN
from sklearn.neighbors import KNeighborsClassifier
sklearn_knn = KNeighborsClassifier(n_neighbors=k)
sklearn_knn.fit(X_train, y_train)
sklearn_knn_predictions = sklearn_knn.predict(X_test)
sklearn_knn_accuracy = accuracy_score(y_test, sklearn_knn_predictions)
print(f"Scikit-learn的KNN (k={k}) 准确率: {sklearn_knn_accuracy:.4f}")
print("-" * 30)

# 算法二：朴素贝叶斯
class GaussianNaiveBayes:
    def fit(self, X, y):
        n_samples, n_features = X.shape
        self._classes = np.unique(y)
        n_classes = len(self._classes)

        # 初始化均值、方差和先验概率
        self._mean = np.zeros((n_classes, n_features), dtype=np.float64)
        self._var = np.zeros((n_classes, n_features), dtype=np.float64)
        self._priors = np.zeros(n_classes, dtype=np.float64)

        # 按类别计算均值、方差和先验概率
        for idx, c in enumerate(self._classes):
            X_c = X[y == c]
            self._mean[idx, :] = X_c.mean(axis=0)
            self._var[idx, :] = X_c.var(axis=0)
            self._priors[idx] = X_c.shape[0] / float(n_samples)

    def predict(self, X):
        y_pred = [self._predict(x) for x in X]
        return np.array(y_pred)

    def _predict(self, x):
        posteriors = []

        # 计算每个类别的后验概率
        for idx, c in enumerate(self._classes):
            prior = np.log(self._priors[idx])
            # 使用高斯概率密度函数计算似然度，并取对数避免数值下溢
            class_conditional = np.sum(np.log(self._pdf(idx, x)))
            posterior = prior + class_conditional
            posteriors.append(posterior)
            
        # 返回后验概率最大的类别
        return self._classes[np.argmax(posteriors)]

    # 高斯概率密度函数
    def _pdf(self, class_idx, x):
        mean = self._mean[class_idx]
        var = self._var[class_idx]
        numerator = np.exp(- (x - mean)**2 / (2 * var))
        denominator = np.sqrt(2 * np.pi * var)
        # 加上一个极小值防止除以零
        return numerator / (denominator + 1e-9)

# --- 演示与对比 ---
print("\n算法二：高斯朴素贝叶斯 (Gaussian Naive Bayes)")

# 手动实现的朴素贝叶斯
my_nb = GaussianNaiveBayes()
my_nb.fit(X_train, y_train)
my_nb_predictions = my_nb.predict(X_test)
my_nb_accuracy = accuracy_score(y_test, my_nb_predictions)
print(f"手动实现的朴素贝叶斯准确率: {my_nb_accuracy:.4f}")

# Scikit-learn的朴素贝叶斯
from sklearn.naive_bayes import GaussianNB
sklearn_nb = GaussianNB()
sklearn_nb.fit(X_train, y_train)
sklearn_nb_predictions = sklearn_nb.predict(X_test)
sklearn_nb_accuracy = accuracy_score(y_test, sklearn_nb_predictions)
print(f"Scikit-learn的朴素贝叶斯准确率: {sklearn_nb_accuracy:.4f}")
print("-" * 30)

# 算法三：逻辑回归

# 手动实现逻辑回归
class LogisticRegression:
    def __init__(self, learning_rate=0.01, n_iterations=1000):
        self.lr = learning_rate
        self.n_iters = n_iterations
        self.weights = None
        self.bias = None

    def _sigmoid(self, z):
        return 1 / (1 + np.exp(-z))

    def fit(self, X, y):
        n_samples, n_features = X.shape
        # 初始化参数
        self.weights = np.zeros(n_features)
        self.bias = 0

        # 梯度下降
        for _ in range(self.n_iters):
            # 线性模型: z = w*x + b
            linear_model = np.dot(X, self.weights) + self.bias
            # 应用sigmoid函数得到预测概率
            y_predicted = self._sigmoid(linear_model)

            # 计算梯度
            dw = (1 / n_samples) * np.dot(X.T, (y_predicted - y))
            db = (1 / n_samples) * np.sum(y_predicted - y)

            # 更新参数
            self.weights -= self.lr * dw
            self.bias -= self.lr * db

    def predict(self, X):
        linear_model = np.dot(X, self.weights) + self.bias
        y_predicted = self._sigmoid(linear_model)
        # 以0.5为阈值进行分类
        y_predicted_cls = [1 if i > 0.5 else 0 for i in y_predicted]
        return np.array(y_predicted_cls)

# --- 演示与对比 ---
print("\n算法三：逻辑回归 (Logistic Regression)")

# 手动实现的逻辑回归
my_lr = LogisticRegression(learning_rate=0.1, n_iterations=1000)
my_lr.fit(X_train, y_train)
my_lr_predictions = my_lr.predict(X_test)
my_lr_accuracy = accuracy_score(y_test, my_lr_predictions)
print(f"手动实现的逻辑回归准确率: {my_lr_accuracy:.4f}")

# Scikit-learn的逻辑回归
from sklearn.linear_model import LogisticRegression as SklearnLR
# solver='liblinear'是一个常用的优化器，max_iter增加迭代次数保证收敛
sklearn_lr = SklearnLR(solver='liblinear', random_state=42)
sklearn_lr.fit(X_train, y_train)
sklearn_lr_predictions = sklearn_lr.predict(X_test)
sklearn_lr_accuracy = accuracy_score(y_test, sklearn_lr_predictions)
print(f"Scikit-learn的逻辑回归准确率: {sklearn_lr_accuracy:.4f}")
print("-" * 30)

results = {
    "算法": ["K-近邻 (KNN)", "朴素贝叶斯 (Naive Bayes)", "逻辑回归 (Logistic Regression)"],
    "手动实现准确率": [my_knn_accuracy, my_nb_accuracy, my_lr_accuracy],
    "Sklearn实现准确率": [sklearn_knn_accuracy, sklearn_nb_accuracy, sklearn_lr_accuracy]
}

results_df = pd.DataFrame(results)
print("\n--- 实验性能对比总结 ---")
print(results_df)