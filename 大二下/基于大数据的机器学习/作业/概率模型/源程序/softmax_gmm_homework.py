import numpy as np


def softmax(z):
    z = z - np.max(z, axis=1, keepdims=True)
    exp_z = np.exp(z)
    return exp_z / np.sum(exp_z, axis=1, keepdims=True)


def run_softmax_regression(seed=42):
    rng = np.random.default_rng(seed)
    samples_per_class = 1000
    class_num = 3

    means = np.array([[0.0, 0.0], [4.0, 4.0], [-4.0, 4.0]])
    covs = np.array(
        [
            [[1.0, 0.2], [0.2, 1.0]],
            [[1.0, -0.2], [-0.2, 1.0]],
            [[1.0, 0.1], [0.1, 1.0]],
        ]
    )

    x = np.vstack(
        [
            rng.multivariate_normal(means[k], covs[k], samples_per_class)
            for k in range(class_num)
        ]
    )
    y = np.repeat(np.arange(class_num), samples_per_class)

    index = rng.permutation(len(y))
    x = x[index]
    y = y[index]

    train_size = int(0.8 * len(y))
    x_train, x_test = x[:train_size], x[train_size:]
    y_train, y_test = y[:train_size], y[train_size:]

    mean = x_train.mean(axis=0)
    std = x_train.std(axis=0)
    x_train = (x_train - mean) / std
    x_test = (x_test - mean) / std

    x_train = np.c_[np.ones(len(x_train)), x_train]
    x_test = np.c_[np.ones(len(x_test)), x_test]
    y_one_hot = np.eye(class_num)[y_train]

    weight = np.zeros((x_train.shape[1], class_num))
    learning_rate = 0.1
    max_iter = 3000

    for _ in range(max_iter):
        prob = softmax(x_train @ weight)
        gradient = x_train.T @ (prob - y_one_hot) / len(x_train)
        weight -= learning_rate * gradient

    y_pred = np.argmax(x_test @ weight, axis=1)
    accuracy = np.mean(y_pred == y_test)
    return accuracy, weight


def normal_pdf(x, mean, var):
    return np.exp(-0.5 * (x - mean) ** 2 / var) / np.sqrt(2.0 * np.pi * var)


def estimate_gmm_by_em():
    x = np.array(
        [-67, -48, 6, 8, 14, 16, 23, 24, 28, 29, 41, 49, 56, 60, 75],
        dtype=float,
    )

    pi = 0.3
    mu1 = -55.0
    var1 = 100.0
    mu2 = 30.0
    var2 = 500.0

    for _ in range(10000):
        old_params = np.array([pi, mu1, var1, mu2, var2])

        p1 = pi * normal_pdf(x, mu1, var1)
        p2 = (1.0 - pi) * normal_pdf(x, mu2, var2)
        gamma = p1 / (p1 + p2)

        n1 = np.sum(gamma)
        n2 = np.sum(1.0 - gamma)
        pi = n1 / len(x)
        mu1 = np.sum(gamma * x) / n1
        mu2 = np.sum((1.0 - gamma) * x) / n2
        var1 = np.sum(gamma * (x - mu1) ** 2) / n1
        var2 = np.sum((1.0 - gamma) * (x - mu2) ** 2) / n2

        new_params = np.array([pi, mu1, var1, mu2, var2])
        if np.max(np.abs(new_params - old_params)) < 1e-10:
            break

    return pi, mu1, var1, mu2, var2


if __name__ == "__main__":
    acc, w = run_softmax_regression()
    print(f"Softmax test accuracy A = {acc:.4f}")
    print("Weight matrix:")
    print(w)

    pi, mu1, var1, mu2, var2 = estimate_gmm_by_em()
    print("\nTwo-component GMM parameters:")
    print(f"pi1 = {pi:.4f}, pi2 = {1 - pi:.4f}")
    print(f"mu1 = {mu1:.4f}, sigma1^2 = {var1:.4f}")
    print(f"mu2 = {mu2:.4f}, sigma2^2 = {var2:.4f}")
