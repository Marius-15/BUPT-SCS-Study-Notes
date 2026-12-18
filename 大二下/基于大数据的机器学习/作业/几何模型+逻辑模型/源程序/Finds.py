def find_s(samples, labels):
    # 根据正例逐步求最具体假设
    hypothesis = None

    for sample, label in zip(samples, labels):
        if label != "Yes":
            continue

        if hypothesis is None:
            hypothesis = sample[:]
            continue

        for i in range(len(hypothesis)):
            if hypothesis[i] != sample[i]:
                hypothesis[i] = "?"

    return hypothesis


def main():
    # 训练数据：前6列是属性，最后用Yes/No表示是否为正例
    dataset = [
        ["Sunny", "Warm", "Normal", "Strong", "Warm", "Same", "Yes"],
        ["Sunny", "Warm", "High", "Strong", "Warm", "Same", "Yes"],
        ["Rainy", "Cold", "High", "Strong", "Warm", "Change", "No"],
        ["Sunny", "Warm", "High", "Strong", "Cool", "Change", "Yes"],
    ]

    samples = [row[:-1] for row in dataset]
    labels = [row[-1] for row in dataset]

    print("训练样本：")
    for i, row in enumerate(dataset, start=1):
        print(f"{i}: {row}")

    hypothesis = None
    print("\nFind-S 学习过程：")
    for sample, label in zip(samples, labels):
        if label == "Yes":
            if hypothesis is None:
                hypothesis = sample[:]
            else:
                for i in range(len(hypothesis)):
                    if hypothesis[i] != sample[i]:
                        hypothesis[i] = "?"
            print(f"正例 {sample}\n当前假设: {hypothesis}")

    final_hypothesis = find_s(samples, labels)
    print("\n最终假设：", final_hypothesis)


if __name__ == "__main__":
    main()
