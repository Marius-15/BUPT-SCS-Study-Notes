import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)

# 随机生成第一类数据,中心点在坐标（2，2）
mean1 = [2, 2]
cov1 = [[1, 0], [0, 1]]
data1 = np.random.multivariate_normal(mean1, cov1, 200)

# 随机生成第一类数据,中心点在坐标（6, 6）
mean2 = [6, 6]
cov2 = [[1, 0], [0, 1]]
data2 = np.random.multivariate_normal(mean2, cov2, 200)

# 划分数据集和测试集
train1 = data1[:100]
train2 = data2[:100]
test1 = data1[100:]
test2 = data2[100:]

# Fisher算法训练
m1 = np.mean(train1, axis=0)
m2 = np.mean(train2, axis=0)
s1 = np.dot((train1 - m1).T, (train1 - m1))
s2 = np.dot((train2 - m2).T, (train2 - m2))
sw = s1 + s2
sw_inv = np.linalg.inv(sw)
w = np.dot(sw_inv, (m1 - m2))
y1 = np.dot(w.T, m1)
y2 = np.dot(w.T, m2)
w0 = (y1 + y2) / 2
print("投影方向w =", w)
print("分界点w0 =", w0)

# 测试第一类数据(y > w0)
correct1 = 0
for point in test1:
    y = np.dot(w.T, point)
    if y > w0:
        correct1 += 1

# 测试第二类数据(y < w0)
correct2 = 0
for point in test2:
    y = np.dot(w.T, point)
    if y < w0:
        correct2 += 1

# 计算总准确率
total_test = len(test1) + len(test2)
total_correct = correct1 + correct2
accuracy = total_correct / total_test * 100

print(f"第一类测试数据准确率：{correct1}/100")
print(f"第二类测试数据准确率：{correct2}/100")
print(f"总测试准确率：{accuracy}%")

# 画图展示结果，训练集用圆点，测试集用星星，第一类用蓝色，第二类用红色
plt.scatter(train1[:, 0], train1[:, 1], color="blue", marker="o", label="Train Class 1")
plt.scatter(train2[:, 0], train2[:, 1], color="red", marker="o", label="Train Class 2")
plt.scatter(
    test1[:, 0], test1[:, 1], color="blue", marker="*", s=100, label="Test Class 1"
)
plt.scatter(
    test2[:, 0], test2[:, 1], color="red", marker="*", s=100, label="Test Class 2"
)

# 画分界线
x_min, x_max = plt.xlim()
y_min_line = (w0 - w[0] * x_min) / w[1]
y_max_line = (w0 - w[0] * x_max) / w[1]
plt.plot(
    [x_min, x_max],
    [y_min_line, y_max_line],
    color="black",
    linewidth=2,
    label="Decision Boundary",
)
plt.title(f"Fisher Algorithm (Accuracy: {accuracy}%)")
plt.legend(loc="best")

plt.show()
