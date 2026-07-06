def filter_even(nums):
    new = []
    for i in range(len(nums)):
        if (nums[i] % 2 == 0):
            new.append(nums[i])
        
    return new

def main():
    put = input("请输入：")
    l = []
    put_n = put.split()
    for s in put_n:
        l.append(int(s))
        
            
    result = filter_even(l)
    print(result)
    return

main()