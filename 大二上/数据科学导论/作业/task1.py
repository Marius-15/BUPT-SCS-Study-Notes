def func(a):
    new = ""
    for i in range(len(a)):
        if (a[i] >= 'a' and a[i] <= 'z'):
            new += chr(ord(a[i]) - 32)
        elif (a[i] >= 'A' and a[i] <= 'Z'):
            new += a[i]

    return new


def main():
    a = input("请输入需要转换的字符串")
    new = func(a)
    print(new)
    return

main()
