import numpy as np
import matplotlib.pyplot as plt

# 用fetch_openml下载MNIST数据集
from sklearn.datasets import fetch_openml

# normalized_mutual_info_score算的是聚类的纯度，accuracy_score算的是准确率
from sklearn.metrics import normalized_mutual_info_score, accuracy_score

# mode求众数
from scipy.stats import mode
from sklearn.decomposition import PCA


class CustomKMeans:
    # K值设为3，最大迭代次数设为100，容差设为1e-4，随机种子设为42
    def __init__(self, n_clusters=3, max_iters=100, tol=1e-4, random_state=42):
        self.n_clusters = n_clusters
        self.max_iters = max_iters
        self.tol = tol
        np.random.seed(random_state)

    def _init_centroids(self, X):
        centroids = []
        # 随机选第一个中心
        centroids.append(X[np.random.choice(X.shape[0])])

        for _ in range(1, self.n_clusters):
            distances = np.min(
                np.linalg.norm(X[:, np.newaxis] - np.array(centroids), axis=2), axis=1
            )
            probs = distances / np.sum(distances)
            next_centroid = X[np.random.choice(X.shape[0], p=probs)]
            centroids.append(next_centroid)

        return np.array(centroids)

    def fit(self, X, name="KMeans"):
        self.centroids = self._init_centroids(X)

        # 循环迭代更新
        for i in range(self.max_iters):
            # 计算距离
            distances = np.linalg.norm(X[:, np.newaxis] - self.centroids, axis=2)
            # 分配簇
            self.labels_ = np.argmin(distances, axis=1)
            # 更新聚类中心
            new_centroids = np.zeros_like(self.centroids)

            # 遍历0，1，2三个簇
            for k in range(self.n_clusters):
                # 找出被分配到第K个簇的所有样本点
                cluster_points = X[self.labels_ == k]
                if len(cluster_points) > 0:
                    new_centroids[k] = cluster_points.mean(axis=0)
                else:
                    new_centroids[k] = X[np.random.choice(X.shape[0])]

            # 检查是否收敛
            if np.linalg.norm(self.centroids - new_centroids) < self.tol:
                break

            self.centroids = new_centroids

        return self


def map_clusters_to_labels(clusters, y_true):
    # 生成一个和预测结果一样长的全0数组，用来存转换后的标签
    mapped_labels = np.zeros_like(clusters)

    # 遍历 0, 1, 2 这三个簇
    for i in range(3):
        # 找到属于簇 i 的所有样本的布尔索引
        mask = clusters == i
        if np.sum(mask) > 0:
            # y_true[mask] 取出这个簇里所有样本的真实标签
            mode_result = mode(y_true[mask], keepdims=True)
            mapped_labels[mask] = mode_result.mode[0]

    return mapped_labels  # 返回映射成真实数字后的标签数组


# 多次运行KMeans
def run_kmeans_multiple(X, y, n_runs=5):
    best_acc = 0
    best_nmi = 0
    best_model = None

    for i in range(n_runs):
        kmeans = CustomKMeans(n_clusters=3, random_state=42 + i)
        kmeans.fit(X, name=f"Run {i+1}")

        mapped = map_clusters_to_labels(kmeans.labels_, y)
        acc = accuracy_score(y, mapped)
        nmi = normalized_mutual_info_score(y, kmeans.labels_)

        print(f"Run {i+1}: acc={acc:.4f}, nmi={nmi:.4f}")

        if acc > best_acc:
            best_acc = acc
            best_nmi = nmi
            best_model = kmeans

    return best_acc, best_nmi, best_model


# 下载并加载MNIST数据集
mnist = fetch_openml("mnist_784", version=1, cache=True, parser="auto")
X, y = mnist.data.values, mnist.target.values.astype(int)
target_classes = [3, 5, 8]
mask = np.isin(y, target_classes)
# 用这个布尔数组(mask)过滤掉不需要的数据
X_sub = X[mask]
y_sub = y[mask]
# 数据归一化
X_sub = X_sub / 255.0
print(f"筛选后的数据维度: {X_sub.shape}\n")


# 运行并评估
acc_base, nmi_base, model_base = run_kmeans_multiple(X_sub, y_sub)
print(f"\nK-Means最优准确率: {acc_base:.4f}")
print(f"K-Means最优NMI: {nmi_base:.4f}\n")

# 使用PCA优化
# 实例化 PCA 模型，n_components=10 表示把 784 维的图像压缩成 10 个核心特征
pca = PCA(n_components=10, random_state=42)

# 执行降维转换
X_pca = pca.fit_transform(X_sub)
print(f"PCA降维后数据维度: {X_pca.shape}\n")

acc_opt, nmi_opt, model_opt = run_kmeans_multiple(X_pca, y_sub)
print(f"\nPCA最优准确率: {acc_opt:.4f}")
print(f"PCA最优NMI: {nmi_opt:.4f}\n")

# 可视化聚类中心
# 建立一个画布，1 行 3 列，宽 10 高 3
fig, axes = plt.subplots(1, 3, figsize=(10, 3))
for i, ax in enumerate(axes):
    center_img = model_base.centroids[i].reshape(28, 28)
    ax.imshow(center_img, cmap='gray')
    ax.set_title(f"Cluster {i} Center")

plt.show()
