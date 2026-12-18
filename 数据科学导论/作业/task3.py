def count_vowels(s):
    num = 0
    for i in range(len(s)):
        if (s[i] == 'a' or s[i] == 'A' or s[i] == 'e' or s[i] == 'E' or s[i] == 'i' or s[i] == 'I' or s[i] == 'o' or s[i] == 'O' or s[i] == 'u' or s[i] == 'O'):
            num += 1
    return num

def main():
    a = input("请输入需要处理的字符串：")
    result = count_vowels(a)
    print(result)
    return

main()