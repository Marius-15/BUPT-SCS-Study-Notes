import warnings
warnings.filterwarnings("ignore")

import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.metrics import accuracy_score

# 读取数据
print("Loading MNIST dataset...")
mnist = fetch_openml('mnist_784', version=1, as_frame=False)
X = mnist.data.astype(np.float32) / 255.0
y = mnist.target.astype(int)


X_train_raw, X_test_raw, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Train size:", X_train_raw.shape[0])
print("Test size:", X_test_raw.shape[0])


# 辅助函数
def preprocess_data(X_train, X_test, method="standard"):
    """
    method:
        - "none": 不做额外标准化，只保留 /255 的结果
        - "standard": StandardScaler
        - "minmax": MinMaxScaler
    """
    if method == "none":
        return X_train, X_test

    if method == "standard":
        scaler = StandardScaler()
        X_train_new = scaler.fit_transform(X_train)
        X_test_new = scaler.transform(X_test)
        return X_train_new, X_test_new

    if method == "minmax":
        scaler = MinMaxScaler()
        X_train_new = scaler.fit_transform(X_train)
        X_test_new = scaler.transform(X_test)
        return X_train_new, X_test_new

    raise ValueError("Unknown preprocessing method.")


def run_experiment(
    X_train,
    X_test,
    y_train,
    y_test,
    hidden_neurons=100,
    batch_size=128,
    learning_rate=0.001,
    max_iter=20,
    alpha=0.0001,
    random_state=42
):
    """
    训练单隐层 MLP 并返回准确率和训练时间
    """
    model = MLPClassifier(
        hidden_layer_sizes=(hidden_neurons,),
        activation='relu',
        solver='adam',
        batch_size=batch_size,
        learning_rate_init=learning_rate,
        max_iter=max_iter,
        alpha=alpha,
        random_state=random_state
    )

    start_time = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - start_time

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    return acc, train_time


def save_result_table(df, filename):
    df.to_csv(filename, index=False, encoding="utf-8-sig")
    print(f"Saved: {filename}")


# 默认预处理
X_train_std, X_test_std = preprocess_data(X_train_raw, X_test_raw, method="standard")

# 实验（1）不同隐藏节点数
print("\nExperiment 1: Hidden neurons")
hidden_list = [10, 30, 100, 300, 1000]
results1 = []

for h in hidden_list:
    acc, train_time = run_experiment(
        X_train_std, X_test_std, y_train, y_test,
        hidden_neurons=h,
        batch_size=128,
        learning_rate=0.001,
        max_iter=20,
        alpha=0.0001
    )
    results1.append([h, acc, train_time])
    print(f"hidden={h}, acc={acc:.4f}, time={train_time:.2f}s")

df1 = pd.DataFrame(results1, columns=["Hidden_Neurons", "Test_Accuracy", "Train_Time_s"])
print("\nExperiment 1 Results:")
print(df1)
save_result_table(df1, "exp1_hidden_neurons.csv")


# 实验（2-1）不同 batch size
print("\nExperiment 2-1: Batch size")
batch_list = [32, 64, 128, 256]
results2_batch = []

for b in batch_list:
    acc, train_time = run_experiment(
        X_train_std, X_test_std, y_train, y_test,
        hidden_neurons=100,
        batch_size=b,
        learning_rate=0.001,
        max_iter=20,
        alpha=0.0001
    )
    results2_batch.append([b, acc, train_time])
    print(f"batch={b}, acc={acc:.4f}, time={train_time:.2f}s")

df2_batch = pd.DataFrame(results2_batch, columns=["Batch_Size", "Test_Accuracy", "Train_Time_s"])
print("\nExperiment 2-1 Results:")
print(df2_batch)
save_result_table(df2_batch, "exp2_batch_size.csv")


# 实验（2-2）不同学习率
print("\nExperiment 2-2: Learning rate")
lr_list = [0.1, 0.01, 0.001, 0.0001]
results2_lr = []

for lr in lr_list:
    acc, train_time = run_experiment(
        X_train_std, X_test_std, y_train, y_test,
        hidden_neurons=100,
        batch_size=128,
        learning_rate=lr,
        max_iter=20,
        alpha=0.0001
    )
    results2_lr.append([lr, acc, train_time])
    print(f"lr={lr}, acc={acc:.4f}, time={train_time:.2f}s")

df2_lr = pd.DataFrame(results2_lr, columns=["Learning_Rate", "Test_Accuracy", "Train_Time_s"])
print("\nExperiment 2-2 Results:")
print(df2_lr)
save_result_table(df2_lr, "exp2_learning_rate.csv")


# 实验（2-3）不同迭代次数
print("\nExperiment 2-3: Max iterations")
iter_list = [5, 10, 20, 50]
results2_iter = []

for it in iter_list:
    acc, train_time = run_experiment(
        X_train_std, X_test_std, y_train, y_test,
        hidden_neurons=100,
        batch_size=128,
        learning_rate=0.001,
        max_iter=it,
        alpha=0.0001
    )
    results2_iter.append([it, acc, train_time])
    print(f"max_iter={it}, acc={acc:.4f}, time={train_time:.2f}s")

df2_iter = pd.DataFrame(results2_iter, columns=["Max_Iter", "Test_Accuracy", "Train_Time_s"])
print("\nExperiment 2-3 Results:")
print(df2_iter)
save_result_table(df2_iter, "exp2_max_iter.csv")


# 实验（3）不同标准化方法
print("\nExperiment 3: Normalization methods")
norm_methods = ["none", "standard", "minmax"]
results3 = []

for method in norm_methods:
    X_train_use, X_test_use = preprocess_data(X_train_raw, X_test_raw, method=method)

    acc, train_time = run_experiment(
        X_train_use, X_test_use, y_train, y_test,
        hidden_neurons=100,
        batch_size=128,
        learning_rate=0.001,
        max_iter=20,
        alpha=0.0001
    )
    results3.append([method, acc, train_time])
    print(f"norm={method}, acc={acc:.4f}, time={train_time:.2f}s")

df3 = pd.DataFrame(results3, columns=["Normalization_Method", "Test_Accuracy", "Train_Time_s"])
print("\nExperiment 3 Results:")
print(df3)
save_result_table(df3, "exp3_normalization.csv")

# 实验（4）不同正则化强度
print("\nExperiment 4: Regularization alpha")
alpha_list = [0.0001, 0.001, 0.01, 0.1]
results4 = []

for a in alpha_list:
    acc, train_time = run_experiment(
        X_train_std, X_test_std, y_train, y_test,
        hidden_neurons=100,
        batch_size=128,
        learning_rate=0.001,
        max_iter=20,
        alpha=a
    )
    results4.append([a, acc, train_time])
    print(f"alpha={a}, acc={acc:.4f}, time={train_time:.2f}s")

df4 = pd.DataFrame(results4, columns=["Alpha", "Test_Accuracy", "Train_Time_s"])
print("\nExperiment 4 Results:")
print(df4)
save_result_table(df4, "exp4_regularization.csv")


# 简单绘图
plt.figure(figsize=(8, 5))
plt.plot(df1["Hidden_Neurons"], df1["Test_Accuracy"], marker='o')
plt.xlabel("Hidden Neurons")
plt.ylabel("Test Accuracy")
plt.title("Effect of Hidden Neurons on Accuracy")
plt.grid(True)
plt.savefig("exp1_hidden_neurons.png")
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(df2_batch["Batch_Size"], df2_batch["Test_Accuracy"], marker='o')
plt.xlabel("Batch Size")
plt.ylabel("Test Accuracy")
plt.title("Effect of Batch Size on Accuracy")
plt.grid(True)
plt.savefig("exp2_batch_size.png")
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(df2_lr["Learning_Rate"].astype(str), df2_lr["Test_Accuracy"], marker='o')
plt.xlabel("Learning Rate")
plt.ylabel("Test Accuracy")
plt.title("Effect of Learning Rate on Accuracy")
plt.grid(True)
plt.savefig("exp2_learning_rate.png")
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(df2_iter["Max_Iter"], df2_iter["Test_Accuracy"], marker='o')
plt.xlabel("Max Iter")
plt.ylabel("Test Accuracy")
plt.title("Effect of Max Iter on Accuracy")
plt.grid(True)
plt.savefig("exp2_max_iter.png")
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(df3["Normalization_Method"], df3["Test_Accuracy"], marker='o')
plt.xlabel("Normalization Method")
plt.ylabel("Test Accuracy")
plt.title("Effect of Normalization on Accuracy")
plt.grid(True)
plt.savefig("exp3_normalization.png")
plt.close()

plt.figure(figsize=(8, 5))
plt.plot(df4["Alpha"].astype(str), df4["Test_Accuracy"], marker='o')
plt.xlabel("Regularization Alpha")
plt.ylabel("Test Accuracy")
plt.title("Effect of Regularization on Accuracy")
plt.grid(True)
plt.savefig("exp4_regularization.png")
plt.close()

print("\nAll experiments finished.")
print("CSV tables and figures have been saved.")