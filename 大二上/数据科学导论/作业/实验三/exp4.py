# 引入必要的数据预处理库和可视化工具
import pandas as pd
import numpy as np
from sklearn.impute import KNNImputer
from sklearn.preprocessing import StandardScaler, KBinsDiscretizer
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams['font.sans-serif'] = ['SimHei']  
plt.rcParams['axes.unicode_minus'] = False 

#读取数据并将其存入dataframe的数据结构中并命名为"df"
df = pd.read_csv('house_train.csv')

# （1）缺失值的检测与缺失值处理

# 计算每个特征的缺失值总数
missing_values_series = df.isnull().sum()

# 筛选出那些真正存在缺失值的特征
missing_values = missing_values_series[missing_values_series > 0]

if not missing_values.empty:
    print("检测到以下特征存在缺失值及其数量：")
    print(missing_values)
else:
    print("数据集中没有缺失值。")
    
if not missing_values.empty:
    # 使用K近邻（KNN）方法填充缺失值
    imputer = KNNImputer(n_neighbors=5)
    # 获取数值列的名称
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
    df[numeric_cols] = imputer.fit_transform(df[numeric_cols])
    print("缺失值填充完毕。")
else:
    print("数据完整，无需处理缺失值。")
    
# （2）异常值检测与处理
numeric_features = df.select_dtypes(include=np.number).columns
# 异常值检测 (使用箱线图可视化)


# 使用3σ法则进行定量识别
outliers_info = []
for col in numeric_features:
    mean = df[col].mean()
    std = df[col].std()
    threshold = 3 * std
    outlier_mask = (df[col] < mean - threshold) | (df[col] > mean + threshold)
    if outlier_mask.any():
        outliers_info.append(f"特征 '{col}' 检测到 {outlier_mask.sum()} 个异常值。")

if outliers_info:
    print("\n根据3σ法则检测到异常值：")
    for info in outliers_info:
        print(info)
else:
    print("\n根据3σ法则，未在数值特征中检测到明显的异常值。")


# 异常值处理 (使用盖帽法)
print("使用盖帽法（Capping）处理异常值，将超出 [μ-3σ, μ+3σ] 范围的值替换为边界值。")
df_cleaned = df.copy()
for col in numeric_features:
    mean = df_cleaned[col].mean()
    std = df_cleaned[col].std()
    upper_bound = mean + 3 * std
    lower_bound = mean - 3 * std
    # 使用 np.clip 将值限制在边界内
    df_cleaned[col] = np.clip(df_cleaned[col], lower_bound, upper_bound)
print("异常值处理完毕。")


# （3）特征间的相关性分析
numeric_df = df_cleaned.select_dtypes(include=np.number)
correlation_matrix = numeric_df.corr()

print("\n绘制特征相关性热力图")
plt.figure(figsize=(12, 10))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt='.2f', linewidths=.5)
plt.title('特征相关性热力图', fontsize=16)
plt.show()

print("\n各特征与房价(price)的相关系数（降序排列）")
price_correlation = correlation_matrix['price'].sort_values(ascending=False)
print(price_correlation)

# （4）对price属性进行标准化
print("\n使用Z-score方法对'price'进行标准化")
scaler = StandardScaler()
# StandardScaler需要二维数组输入，因此使用 [[]]
df_cleaned['price_standardized'] = scaler.fit_transform(df_cleaned[['price']])
print("标准化前后的'price'属性对比：")
print(df_cleaned[['price', 'price_standardized']].to_string())

# （5）根据price属性进行离散化
print("\n将'price'属性进行等宽离散化（分为4个等级）")
# n_bins: 分箱数量; encode: 'ordinal'表示编码为0,1,2,3...; strategy: 'uniform'表示等宽
discretizer = KBinsDiscretizer(n_bins=4, encode='ordinal', strategy='uniform')
df_cleaned['price_discrete'] = discretizer.fit_transform(df_cleaned[['price']])
df_cleaned['price_discrete'] = df_cleaned['price_discrete'].astype(int)

print("离散化前后的'price'属性对比：")
print(df_cleaned[['price', 'price_discrete']].to_string())

print("\n各价格区间的样本数量分布：")
print(df_cleaned['price_discrete'].value_counts().sort_index().rename(index={0:'低', 1:'中', 2:'高', 3:'极高'}))

# （6）找出与price相关性最高的三个特征并解释

# price自身与自身的相关性为1，所以我们取索引为1, 2, 3的特征
top_3_features = price_correlation.index[1:4].tolist()

print(f"\n与房价 (price) 相关性最高的三个特征是: {', '.join(top_3_features)}")

print("\n合理的解释")

# 遍历找到的三个特征，并给出深入解释
for i, feature in enumerate(top_3_features):
    correlation_value = price_correlation[feature]
    
    print(f"\n{i+1}. 特征: '{feature}' (相关系数: {correlation_value:.2f})")
    
    # 针对不同特征给出定制化解释
    if feature == 'area':
        print("   解释: 这是影响房价最直观、最核心的因素。通常情况下，房屋的建筑面积越大，其总价也越高。这与数据结果呈现的强正相关完全吻合。")
    elif feature == 'School' or feature == 'traffic' or feature == 'shockproof' or feature == 'green_rate':
         print("   解释: 这是一个正向影响因素。更多的学校、更便利的交通、更高的抗震指数或绿化率都代表了更高的居住质量和价值，因此与房价呈正相关是符合逻辑的。")
    elif feature == 'crime_rate' or feature == 'pm25':
        if correlation_value > 0:
            # 解释伪相关现象
            print("   解释: 数据显示该特征与房价呈正相关，这与现实逻辑相悖。这很可能是一种'伪相关'。真正的原因或许是更核心的'城市化'或'经济繁荣度'因素。房价高的市中心区域，由于人口密集、活动频繁，其犯罪率和污染指数也相应较高。因此，不是高犯罪率/污染导致了高房价，而是经济因素同时推高了这两者。")
        else:
            # 正常情况下的解释
            print("   解释: 这是一个负向影响因素。高犯罪率/污染通常意味着较差的居住环境和安全感，会导致住房需求下降，从而拉低房价。数据呈现的负相关关系符合现实逻辑。")
    else:
        # 通用解释
        relation = "正相关" if correlation_value > 0 else "负相关"
        print(f"   解释: 该特征与房价存在显著的 {relation}。")