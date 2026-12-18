import numpy as np
import matplotlib.pyplot as plt

# 从tensorflow中导入自带的mnist数据集工具
from tensorflow.keras.datasets import mnist

# load_data()自动把数据分成训练集train和测试集test，x代表图片本身，y代表图片对应的真实数字标签（0-9）
(x_train, y_train), (x_test, y_test) = mnist.load_data()

# 查看数据集里一共有多少张图片以及图片的尺寸
print(
    f"训练集包含{x_train.shape[0]}张图片，每张图片的尺寸是{x_train.shape[1]}x{x_train.shape[2]}像素。"
)
print(f"测试集包含{x_test.shape[0]}张图片。")

# 查看像素值的范围
min_pixel = np.min(x_train)
max_pixel = np.max(x_train)
print(f"图片的像素值范围是：最小{min_pixel}，最大{max_pixel}。")

# 统计训练集中，数字0-9各有多少张图片,np.unique可以找出数组中所有不同的值，并用return_counts=True算出它们出现的次数
unique_digits, counts = np.unique(y_train, return_counts=True)
print(f"训练集中各个数字的数量统计：")
for digit, count in zip(unique_digits, counts):
    print(f"数字{digit}共有{count}张")

# 可视化，展示前10张图片，figsize=(10,5)表示图板的宽度和高度
plt.figure(figsize=(10, 5))

for i in range(10):
    # 画一个2行5列的网格，当前画在第i+1个位置
    plt.subplot(2, 5, i + 1)
    image = x_train[i]
    label = y_train[i]

    # 用imshow把这个28*28的矩阵当成图片画出来，cmap='gray'表示画成黑白灰度图
    plt.imshow(image, cmap="gray")
    # 加小标题
    plt.title(f"Label: {label}")
    # 去掉横纵坐标的刻度
    plt.axis("off")

# 加总标题
plt.suptitle("MNIST Dataset - First 10 Samples", fontsize=16)
plt.show()
