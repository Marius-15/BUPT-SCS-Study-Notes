import math
from pprint import pprint

def calc_entropy(dataset):
    # 先统计每个类别出现了多少次
    label_count = {}
    for row in dataset:
        label = row[-1]
        if label not in label_count:
            label_count[label] = 0
        label_count[label] += 1

    # 按照信息熵公式计算
    entropy = 0.0
    total = len(dataset)
    for count in label_count.values():
        prob = count / total
        entropy -= prob * math.log2(prob)

    return entropy


def split_dataset(dataset, axis, value):
    # 取出某个属性等于指定值的样本
    # 同时把这个属性删掉，后面继续往下分的时候就不用它了
    new_dataset = []
    for row in dataset:
        if row[axis] == value:
            reduced_row = row[:axis] + row[axis + 1 :]
            new_dataset.append(reduced_row)

    return new_dataset


def choose_best_feature(dataset, feature_names):
    # 最后一列是类别，所以属性个数要减1
    feature_num = len(dataset[0]) - 1
    base_entropy = calc_entropy(dataset)

    best_info_gain = -1
    best_feature_index = -1

    for i in range(feature_num):
        feature_values = [row[i] for row in dataset]
        unique_values = set(feature_values)

        new_entropy = 0.0
        for value in unique_values:
            sub_dataset = split_dataset(dataset, i, value)
            prob = len(sub_dataset) / len(dataset)
            new_entropy += prob * calc_entropy(sub_dataset)

        info_gain = base_entropy - new_entropy
        print(f"{i + 1}. {feature_names[i]} 的信息增益为: {info_gain:.4f}")

        if info_gain > best_info_gain:
            best_info_gain = info_gain
            best_feature_index = i

    print(f"本轮选择的最优属性是: {feature_names[best_feature_index]}\n")
    return best_feature_index


def majority_vote(class_list):
    # 如果属性都用完了还没完全分干净，就选数量最多的类别
    vote_count = {}
    for label in class_list:
        if label not in vote_count:
            vote_count[label] = 0
        vote_count[label] += 1

    sorted_votes = sorted(vote_count.items(), key=lambda item: item[1], reverse=True)
    return sorted_votes[0][0]


def create_tree(dataset, feature_names):
    class_list = [row[-1] for row in dataset]

    # 如果当前这一批样本全是同一类，就直接返回这个类别
    if class_list.count(class_list[0]) == len(class_list):
        return class_list[0]

    # 如果属性已经分完了，就返回出现最多的类别
    if len(dataset[0]) == 1:
        return majority_vote(class_list)

    print("当前正在比较这些属性:")
    best_feature_index = choose_best_feature(dataset, feature_names)
    best_feature_name = feature_names[best_feature_index]

    tree = {best_feature_name: {}}

    # 这里复制一份，避免递归时把原列表改乱
    remaining_features = feature_names[:]
    del remaining_features[best_feature_index]

    feature_values = [row[best_feature_index] for row in dataset]
    unique_values = set(feature_values)

    for value in unique_values:
        sub_dataset = split_dataset(dataset, best_feature_index, value)
        tree[best_feature_name][value] = create_tree(sub_dataset, remaining_features[:])

    return tree


def classify(tree, feature_names, test_vec):
    first_feature = list(tree.keys())[0]
    second_dict = tree[first_feature]
    feature_index = feature_names.index(first_feature)
    feature_value = test_vec[feature_index]

    result = second_dict.get(feature_value)

    if isinstance(result, dict):
        return classify(result, feature_names, test_vec)

    return result


def main():
    # 课本里的贷款申请样本
    # ID这一列只是编号，对分类没帮助，所以这里不放进特征里
    dataset = [
        ["青年", "否", "否", "一般", "否"],
        ["青年", "否", "否", "好", "否"],
        ["青年", "是", "否", "好", "是"],
        ["青年", "是", "是", "一般", "是"],
        ["青年", "否", "否", "一般", "否"],
        ["中年", "否", "否", "一般", "否"],
        ["中年", "否", "否", "好", "否"],
        ["中年", "是", "是", "好", "是"],
        ["中年", "否", "是", "非常好", "是"],
        ["中年", "否", "是", "非常好", "是"],
        ["老年", "否", "是", "非常好", "是"],
        ["老年", "否", "是", "好", "是"],
        ["老年", "是", "否", "好", "是"],
        ["老年", "是", "否", "非常好", "是"],
        ["老年", "否", "否", "一般", "否"],
    ]

    feature_names = ["年龄", "有工作", "有自己的房子", "信贷情况"]

    print("训练数据如下:")
    for row in dataset:
        print(row)

    print("\n开始构造ID3决策树:")
    tree = create_tree(dataset, feature_names[:])

    print("\n生成的决策树为:")
    pprint(tree, sort_dicts=False)

    test_sample = ["青年", "是", "否", "一般"]
    result = classify(tree, feature_names, test_sample)

    print("\n测试样本为:", test_sample)
    print("分类结果为:", result)


if __name__ == "__main__":
    main()
