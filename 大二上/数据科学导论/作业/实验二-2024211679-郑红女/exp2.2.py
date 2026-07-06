import sys

students = []

def print_menu():
    """显示系统菜单"""
    print("\n===== 学生宿舍管理系统 =====")
    print("1. 按学号查找学生信息")
    print("2. 录入新的学生信息")
    print("3. 显示所有学生信息")
    print("4. 退出系统")
    print("===========================")

def find_student():
    """按学号查找学生信息"""
    if not students:
        print("当前没有任何学生信息记录！")
        return
    
    student_id = input("请输入要查找的学生学号：").strip()
    found = False
    
    for student in students:
        if student['学号'] == student_id:
            print("\n找到以下学生信息：")
            print(f"学号：{student['学号']}")
            print(f"姓名：{student['姓名']}")
            print(f"性别：{student['性别']}")
            print(f"宿舍房间号：{student['宿舍房间号']}")
            print(f"联系电话：{student['联系电话']}")
            found = True
            break
    
    if not found:
        print(f"没有找到学号为 {student_id} 的学生信息！")

def input_student():
    """录入新的学生信息"""
    print("\n----- 录入新学生信息 -----")
    
    # 输入并验证学号
    while True:
        student_id = input("请输入学号：").strip()
        if not student_id:
            print("学号不能为空，请重新输入！")
            continue
        
        # 检查学号是否已存在
        exists = any(s['学号'] == student_id for s in students)
        if exists:
            print("该学号已存在，请重新输入！")
        else:
            break
    
    # 输入并验证姓名
    while True:
        name = input("请输入姓名：").strip()
        if name:
            break
        print("姓名不能为空，请重新输入！")
    
    # 输入并验证性别
    while True:
        gender = input("请输入性别(男/女)：").strip()
        if gender in ['男', '女']:
            break
        print("性别必须为'男'或'女'，请重新输入！")
    
    # 输入并验证宿舍房间号
    while True:
        room = input("请输入宿舍房间号：").strip()
        if room:
            break
        print("宿舍房间号不能为空，请重新输入！")
    
    # 输入并验证联系电话
    while True:
        phone = input("请输入联系电话：").strip()
        if phone:
            break
        print("联系电话不能为空，请重新输入！")
    
    # 创建学生信息字典并添加到列表
    new_student = {
        '学号': student_id,
        '姓名': name,
        '性别': gender,
        '宿舍房间号': room,
        '联系电话': phone
    }
    students.append(new_student)
    print("学生信息录入成功！")

def display_all_students():
    """显示所有学生信息"""
    if not students:
        print("当前没有任何学生信息记录！")
        return
    
    print("\n----- 所有学生信息 -----")
    print(f"共有 {len(students)} 名学生")
    print("-" * 60)
    print(f"{'学号':<10} {'姓名':<8} {'性别':<5} {'宿舍房间号':<10} {'联系电话':<15}")
    print("-" * 60)
    
    for student in students:
        print(f"{student['学号']:<10} {student['姓名']:<8} {student['性别']:<5} "
              f"{student['宿舍房间号']:<10} {student['联系电话']:<15}")
    print("-" * 60)

def main():

    print("欢迎使用学生宿舍管理系统！")
    
    while True:
        print_menu()
        choice = input("请选择功能(1-4)：").strip()
        
        if choice == '1':
            find_student()
        elif choice == '2':
            input_student_info()
        elif choice == '3':
            display_all_students()
        elif choice == '4':
            print("感谢使用，再见！")
            sys.exit(0)
        else:
            print("无效的选择，请输入1-4之间的数字！")
        
        input("\n按回车键继续...")

if __name__ == "__main__":
    main()