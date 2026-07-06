import numpy as np
import matplotlib.pyplot as plt
# 设置参数
b_values = np.arange(2.5, 3.51, 0.01)  # b从2.5到3.5，间隔0.01
x0 = 0.2                               
iterations = 1000                      
last = 100                             
# 用于存储绘图数据
b_list = []
x_list = []
for b in b_values:
    x = x0
    # 先迭代一段过程，让系统进入稳定状态
    for _ in range(iterations - last):
        x = b * x * (1 - x)
    # 记录最后阶段的数值
    current_b_points = []
    for _ in range(last):
        x = b * x * (1 - x)
        b_list.append(b)
        x_list.append(x)
        current_b_points.append(x)
    # 对当前b值的收敛点去重并排序，判断周期性
    # 设定一个极小的误差容忍度来判断数值是否相等
    unique_points = sorted(list(set([round(p, 4) for p in current_b_points])))
# 作出收敛点关于b的取值图
plt.figure(figsize=(10, 6))
plt.scatter(b_list, x_list, s=0.1, c='black')
plt.title(r"Bifurcation diagram of $x_{k+1} = b x_k (1 - x_k)$")
plt.xlabel("b")
plt.ylabel("x (Convergence Points)")
plt.xlim(2.5, 3.5)
plt.grid(True, alpha=0.3)
plt.show()