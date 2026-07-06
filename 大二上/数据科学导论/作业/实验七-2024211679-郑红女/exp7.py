import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import BaggingClassifier, RandomForestClassifier, AdaBoostClassifier
from sklearn.metrics import accuracy_score, classification_report

# 设置随机种子以保证结果可复现
RANDOM_STATE = 42

def load_and_split_data():
    data = load_breast_cancer()
    X = data.data
    y = data.target
    feature_names = data.feature_names
    target_names = data.target_names
    
    # 划分训练集和测试集 (70% 训练, 30% 测试)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=RANDOM_STATE, stratify=y
    )
    
    print(f"数据集加载完成: 总样本数 {X.shape[0]}, 特征数 {X.shape[1]}")
    print(f"训练集大小: {X_train.shape[0]}, 测试集大小: {X_test.shape[0]}\n")
    
    return X_train, X_test, y_train, y_test

def train_single_model(X_train, y_train):
    print("-" * 30)
    print("正在训练基准模型：单个决策树 (Single Decision Tree)...")
    clf = DecisionTreeClassifier(random_state=RANDOM_STATE)
    clf.fit(X_train, y_train)
    return clf

def train_bagging_model(X_train, y_train):
    print("-" * 30)
    print("正在训练集成模型：Bagging (GridSearch调参)...")
    
    # 基分类器
    base_cls = DecisionTreeClassifier(random_state=RANDOM_STATE)
    
    # 定义Bagging模型
    bagging = BaggingClassifier(estimator=base_cls, random_state=RANDOM_STATE)
    
    # 参数网格：调整基学习器数量和采样比例
    param_grid = {
        'n_estimators': [10, 50, 100],
        'max_samples': [0.5, 0.7, 1.0],
        'bootstrap': [True]
    }
    
    grid = GridSearchCV(bagging, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
    grid.fit(X_train, y_train)
    
    print(f"Bagging 最佳参数: {grid.best_params_}")
    return grid.best_estimator_

def train_random_forest_model(X_train, y_train):
    print("-" * 30)
    print("正在训练集成模型：随机森林 Random Forest (GridSearch调参)...")
    
    rf = RandomForestClassifier(random_state=RANDOM_STATE)
    
    # 参数网格：调整树的数量和树的最大深度
    param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [None, 10, 20],
        'min_samples_split': [2, 5]
    }
    
    grid = GridSearchCV(rf, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
    grid.fit(X_train, y_train)
    
    print(f"Random Forest 最佳参数: {grid.best_params_}")
    return grid.best_estimator_

def train_adaboost_model(X_train, y_train):
    print("-" * 30)
    print("正在训练集成模型：AdaBoost (GridSearch调参)...")
    
    # AdaBoost通常使用弱分类器（如浅层决策树）
    base_cls = DecisionTreeClassifier(max_depth=1, random_state=RANDOM_STATE)
    
    ada = AdaBoostClassifier(estimator=base_cls, random_state=RANDOM_STATE)
    
    # 参数网格：调整基学习器数量和学习率
    param_grid = {
        'n_estimators': [50, 100, 200],
        'learning_rate': [0.01, 0.1, 1.0]
    }
    
    grid = GridSearchCV(ada, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
    grid.fit(X_train, y_train)
    
    print(f"AdaBoost 最佳参数: {grid.best_params_}")
    return grid.best_estimator_

def evaluate_models(models_dict, X_test, y_test):
    results = []
    print("\n" + "=" * 60)
    print("模型评估结果对比")
    print("=" * 60)
    
    for name, model in models_dict.items():
        y_pred = model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        results.append({'Model': name, 'Accuracy': acc})
        
        print(f"\n模型名称: {name}")
        print(f"测试集准确率: {acc:.4f}")
        print("详细分类报告:")
        print(classification_report(y_test, y_pred))
    
    # 汇总展示
    results_df = pd.DataFrame(results).sort_values(by='Accuracy', ascending=False)
    print("\n" + "=" * 60)
    print("最终性能排行榜 (Accuracy降序):")
    print(results_df)
    print("=" * 60)
    
    return results_df



if __name__ == "__main__":
    # 1. 数据准备
    X_train, X_test, y_train, y_test = load_and_split_data()
    
    # 2. 训练各个模型
    # (1) 单个模型
    single_tree = train_single_model(X_train, y_train)
    
    # (2) 集成模型 - Bagging
    bagging_model = train_bagging_model(X_train, y_train)
    
    # (3) 集成模型 - Random Forest
    rf_model = train_random_forest_model(X_train, y_train)
    
    # (4) 集成模型 - AdaBoost
    ada_model = train_adaboost_model(X_train, y_train)
    
    # 3. 收集模型
    models = {
        "Single Decision Tree": single_tree,
        "Bagging": bagging_model,
        "Random Forest": rf_model,
        "AdaBoost": ada_model
    }
    
    # 4. 评估与对比
    results_df = evaluate_models(models, X_test, y_test)
    