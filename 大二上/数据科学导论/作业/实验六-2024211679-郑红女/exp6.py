import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import adjusted_rand_score
from sklearn.cluster import KMeans as SklearnKMeans
from sklearn.cluster import DBSCAN as SklearnDBSCAN
from sklearn.cluster import AgglomerativeClustering as SklearnAGNES

# 1. 加载与标准化数据
data = load_breast_cancer()
X = data.data
y = data.target

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 2. 手写 K-means
class KMeans:
    def __init__(self, k=2, max_iters=200, tol=1e-4):
        self.k = k
        self.max_iters = max_iters
        self.tol = tol

    def fit(self, X):
        n_samples, n_features = X.shape
        # 随机初始化质心
        self.centroids = X[np.random.choice(n_samples, self.k, replace=False)]
        self.labels_ = np.zeros(n_samples)

        for _ in range(self.max_iters):
            # 分配标签
            for i in range(n_samples):
                distances = np.linalg.norm(X[i] - self.centroids, axis=1)
                self.labels_[i] = np.argmin(distances)

            # 更新质心
            new_centroids = np.array([X[self.labels_ == i].mean(axis=0) for i in range(self.k)])

            # 若收敛
            if np.linalg.norm(new_centroids - self.centroids) < self.tol:
                break

            self.centroids = new_centroids

    def predict(self, X):
        labels = np.zeros(X.shape[0])
        for i in range(X.shape[0]):
            distances = np.linalg.norm(X[i] - self.centroids, axis=1)
            labels[i] = np.argmin(distances)
        return labels

# 3. 手写 DBSCAN
class DBSCAN:
    def __init__(self, eps=3.0, min_samples=5):
        self.eps = eps
        self.min_samples = min_samples

    def fit(self, X):
        n_samples = X.shape[0]

        # -2 未访问，-1 噪声
        self.labels_ = np.full(n_samples, -2, dtype=int)

        visited = np.zeros(n_samples, dtype=bool)
        cluster_id = 0

        for i in range(n_samples):
            if visited[i]:
                continue

            visited[i] = True
            neighbors = self.region_query(X, i)

            # 若非核心点
            if len(neighbors) < self.min_samples:
                self.labels_[i] = -1
                continue

            # 扩展簇
            self.expand_cluster(X, i, neighbors, cluster_id, visited)
            cluster_id += 1

    def region_query(self, X, point_idx):
        dist = np.linalg.norm(X - X[point_idx], axis=1)
        return np.where(dist <= self.eps)[0]

    def expand_cluster(self, X, point_idx, neighbors, cluster_id, visited):
        self.labels_[point_idx] = cluster_id
        i = 0

        while i < len(neighbors):
            p = neighbors[i]

            if not visited[p]:
                visited[p] = True
                new_neighbors = self.region_query(X, p)

                if len(new_neighbors) >= self.min_samples:
                    neighbors = np.append(neighbors, new_neighbors)

            if self.labels_[p] in [-2, -1]:
                self.labels_[p] = cluster_id

            i += 1


# 4. 手写 AGNES
class AGNES:
    def __init__(self, k=2):
        self.k = k

    def fit(self, X):
        n_samples = X.shape[0]
        clusters = [[i] for i in range(n_samples)]

        while len(clusters) > self.k:
            min_dist = np.inf
            merge_pair = None

            # 找最小距离簇对
            for i in range(len(clusters)):
                for j in range(i + 1, len(clusters)):
                    dist = self.cluster_distance(X, clusters[i], clusters[j])
                    if dist < min_dist:
                        min_dist = dist
                        merge_pair = (i, j)

            a, b = merge_pair
            clusters[a] += clusters[b]
            clusters.pop(b)

        # 重新编号标签
        self.labels_ = np.zeros(n_samples, dtype=int)
        for cid, c in enumerate(clusters):
            for idx in c:
                self.labels_[idx] = cid

    def cluster_distance(self, X, c1, c2):
        min_d = np.inf
        for i in c1:
            for j in c2:
                d = np.linalg.norm(X[i] - X[j])
                min_d = min(min_d, d)
        return min_d


# 5. 运行手写聚类算法
kmeans = KMeans(k=2)
kmeans.fit(X_scaled)
kmeans_labels = kmeans.labels_

dbscan = DBSCAN(eps=3.0, min_samples=5)
dbscan.fit(X_scaled)
dbscan_labels = dbscan.labels_

agnes = AGNES(k=2)
agnes.fit(X_scaled)
agnes_labels = agnes.labels_

# 6. sklearn 聚类
sk_kmeans = SklearnKMeans(n_clusters=2)
sk_kmeans_labels = sk_kmeans.fit_predict(X_scaled)

sk_dbscan = SklearnDBSCAN(eps=3.0, min_samples=5)
sk_dbscan_labels = sk_dbscan.fit_predict(X_scaled)

sk_agnes = SklearnAGNES(n_clusters=2)
sk_agnes_labels = sk_agnes.fit_predict(X_scaled)

# 7. 六种聚类可视化
fig, axs = plt.subplots(2, 3, figsize=(15, 10))

axs[0, 0].scatter(X_scaled[:, 0], X_scaled[:, 1], c=kmeans_labels)
axs[0, 0].set_title("K-means (handwritten)")

axs[0, 1].scatter(X_scaled[:, 0], X_scaled[:, 1], c=dbscan_labels)
axs[0, 1].set_title("DBSCAN (handwritten)")

axs[0, 2].scatter(X_scaled[:, 0], X_scaled[:, 1], c=agnes_labels)
axs[0, 2].set_title("AGNES (handwritten)")

axs[1, 0].scatter(X_scaled[:, 0], X_scaled[:, 1], c=sk_kmeans_labels)
axs[1, 0].set_title("K-means (sklearn)")

axs[1, 1].scatter(X_scaled[:, 0], X_scaled[:, 1], c=sk_dbscan_labels)
axs[1, 1].set_title("DBSCAN (sklearn)")

axs[1, 2].scatter(X_scaled[:, 0], X_scaled[:, 1], c=sk_agnes_labels)
axs[1, 2].set_title("AGNES (sklearn)")

plt.tight_layout()
plt.show()

# 8. 单图保存
plt.figure()
plt.scatter(X_scaled[:, 0], X_scaled[:, 1], c=kmeans_labels)
plt.title("K-means (handwritten)")
plt.savefig("kmeans_hand.png")

plt.figure()
plt.scatter(X_scaled[:, 0], X_scaled[:, 1], c=dbscan_labels)
plt.title("DBSCAN (handwritten)")
plt.savefig("dbscan_hand.png")

plt.figure()
plt.scatter(X_scaled[:, 0], X_scaled[:, 1], c=agnes_labels)
plt.title("AGNES (handwritten)")
plt.savefig("agnes_hand.png")

# 9. 性能评价（ARI）

print("ARI - KMeans hand:\t", adjusted_rand_score(y, kmeans_labels))
print("ARI - DBSCAN hand:\t", adjusted_rand_score(y, dbscan_labels))
print("ARI - AGNES hand:\t", adjusted_rand_score(y, agnes_labels))
print("ARI - KMeans sklearn:\t", adjusted_rand_score(y, sk_kmeans_labels))
print("ARI - DBSCAN sklearn:\t", adjusted_rand_score(y, sk_dbscan_labels))
print("ARI - AGNES sklearn:\t", adjusted_rand_score(y, sk_agnes_labels))
