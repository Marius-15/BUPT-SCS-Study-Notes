import os

os.environ["TORCH_DISABLE_DYNAMO"] = "1"

import torch
import torch.nn as nn
import numpy as np


# 1. 构造序列数据
# 数据规律：0,1,2,3,4,5,6,7,8,9 循环出现
data = np.array([i % 10 for i in range(200)], dtype=np.float32)

seq_length = 5
x_data = []
y_data = []

for i in range(len(data) - seq_length):
    x_data.append(data[i : i + seq_length])
    y_data.append(data[i + seq_length])

x_data = np.array(x_data)
y_data = np.array(y_data)

# LSTM 输入格式：[样本数, 时间步, 特征数]
x_train = torch.tensor(x_data).unsqueeze(-1)
y_train = torch.tensor(y_data).unsqueeze(-1)


# 2. 定义 LSTM 网络
class LSTMModel(nn.Module):
    def __init__(self, input_size=1, hidden_size=32, output_size=1):
        super(LSTMModel, self).__init__()
        self.hidden_size = hidden_size
        self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        out, (h_n, c_n) = self.lstm(x)
        # 取最后一个时间步的输出
        out = out[:, -1, :]
        out = self.fc(out)
        return out


model = LSTMModel()
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)


# 3. 训练模型
epochs = 300

for epoch in range(epochs):
    output = model(x_train)
    loss = criterion(output, y_train)

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    if (epoch + 1) % 50 == 0:
        print(f"Epoch [{epoch + 1}/{epochs}], Loss: {loss.item():.4f}")


# 4. 测试模型
test_seq = torch.tensor([[5, 6, 7, 8, 9]], dtype=torch.float32).unsqueeze(-1)
pred = model(test_seq)

print("\n测试序列：5, 6, 7, 8, 9")
print("模型预测的下一个数字：", round(pred.item(), 2))
print("理论上的下一个数字：0")
