def reverse_str(s):
    new = ""
    for i in range (len(s)):
        new = s[i] + new
    return new

def main():
    a = input("请输入需要处理的字符串：")
    result = reverse_str(a)
    print(result)
    return

main()