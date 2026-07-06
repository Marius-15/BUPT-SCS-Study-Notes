def func(s):
    new = ""
    for char in s:
        new = char + new
        
    return new

def main():
    s = input("请输入：")
    new = func(s)
    re = list(new)
    print(re)
    return

main()