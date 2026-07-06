# 导入random模块，用于生成随机数
import random

# 生成包含20个1-100之间随机整数的列表，模拟20名学生的成绩
score=[random.randint(1,100) for i in range(20)]

def degree(score):
    
    """
    根据成绩判断等级的函数
    参数：score - 学生的分数（整数）
    返回值：等级字符串（'A'/'B'/'C'）
    等级规则：
    90 < score <= 100 → 'A'
    80 < score <= 90 → 'B'
    其他分数（<=80）→ 'C'
    """
    
    if(90<score<=100):
        # 分数在91-100之间为A
        return 'A'
    elif(80<score<=90):
        # 分数在81-90之间为B
        return 'B'
    else:
        # 分数在80及以下为C
        return 'C'
    
# 遍历成绩列表，获取每个学生的索引、分数和等级并打印
for i,score in enumerate(score):
    
    # 调用degree函数计算等级
    grade=degree(score)
    # 打印结果（原代码缩进错误，print应在循环内部）
    print(f"学生{i}:成绩{score}，等级{grade}")

    