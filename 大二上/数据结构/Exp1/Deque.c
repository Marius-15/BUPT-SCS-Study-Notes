#include <stdio.h>
#include <stdlib.h>
#include <string.h>

//建立双端队列的数据结构
typedef struct deque {
    const char **data;
    int front;
    int rear;
    int capacity;
    int current_index;    //用于浏览器历史记录的当前索引
} Deque;

//判断双端队列是否为空
int is_empty(Deque* deque) {
    return (deque->front == deque->rear);
}

//判断双端队列是否为满
int is_full(Deque* deque) {
    return ((deque->rear + 1) % deque->capacity == deque->front);
}


//创建双端队列
Deque* create_deque(int capacity) {
    Deque* deque = (Deque*)malloc(sizeof(Deque));
    deque->capacity = capacity + 1; 
    deque->data = (const char**)malloc(deque->capacity * sizeof(const char*));
    deque->front = 0; // front 指向第一个元素
    deque->rear = 0;  // rear 指向最后一个元素的下一个位置
    deque->current_index = -1;
    return deque;
}

//在双端队列前端添加元素
void add_front(Deque* deque, const char* item) {
    if (is_full(deque)) {
        printf("Deque is full\n");
        return;
    }
    // front 指针向前移动一位（如果为0则绕到末尾）
    deque->front = (deque->front - 1 + deque->capacity) % deque->capacity;
    deque->data[deque->front] = item;
}

//在双端队列后端添加元素
void add_rear(Deque* deque, const char* item) {
    if (is_full(deque)) {
        printf("Deque is full\n");
        return;
    }
    // 在 rear 位置放入元素，然后 rear 向后移动一位
    deque->data[deque->rear] = item;
    deque->rear = (deque->rear + 1) % deque->capacity;
}

//移除并返回队列前端的元素，若队列为空返回None或抛出异常
const char* remove_front(Deque* deque) {
    if (is_empty(deque)) {
        return "None";
    }
    const char* item = deque->data[deque->front];
    // front 指针向后移动一位
    deque->front = (deque->front + 1) % deque->capacity;
    return item;
}

//移除并返回队列后端的元素，若队列为空返回None或抛出异常
const char* remove_rear(Deque* deque) {
    if (is_empty(deque)) {
        return "None";
    }
    // rear 指针先向前移动一位，然后返回该位置的元素
    deque->rear = (deque->rear - 1 + deque->capacity) % deque->capacity;
    const char* item = deque->data[deque->rear];
    return item;
}

//返回队列前端的元素（不移除）
const char* peek_front(Deque* deque) {
    if (is_empty(deque)) {
        return "None";
    }
    return deque->data[deque->front];
}

//返回队列中指定位置的元素（不移除），支持随机访问
const char* get_at(Deque* deque, int index) {
    if (is_empty(deque) || index < 0 || index >= size(deque)) {
        return "None";
    }
    int physical_index = (deque->front + index) % deque->capacity;
    return deque->data[physical_index];
}

//返回队列后端的元素（不移除）
const char* peek_rear(Deque* deque) {
    if (is_empty(deque)) {
        return "None";
    }
    // rear 指向的是下一个可用位置，所以要先减1
    int last_item_index = (deque->rear - 1 + deque->capacity) % deque->capacity;
    return deque->data[last_item_index];
}

//返回队列当前的大小
int size(Deque* deque) {
    return (deque->rear - deque->front + deque->capacity) % deque->capacity;
}

//动态调整双端队列的容量（使用顺序存储实现）
void resize_deque(Deque* deque, int new_capacity) {
    // 确保新容量足够大
    if (new_capacity < deque->capacity) return;
    const char** new_data = (const char**)malloc(new_capacity * sizeof(const char*));
    int current_size = size(deque);
    // 按逻辑顺序将旧数据复制到新数组
    for (int i = 0; i < current_size; i++) {
        new_data[i] = get_at(deque, i);
    }
    free(deque->data);
    deque->data = new_data;
    deque->capacity = new_capacity;
    deque->front = 0;
    deque->rear = current_size;
}

//释放内存
void free_deque(Deque* deque) {
    free(deque->data);
    free(deque);
}

//主函数用来测试双端队列的所有方法，确保其正确性。

int main() {

    //测试双端队列的所有方法，确保其正确性

    //创建双端队列
    int capacity;
    scanf("%d", &capacity);
    Deque* deque = create_deque(capacity);
    //在队列前端添加元素
    int n;
    scanf("%d", &n);
    for (int i = 0; i < n; i++) {
        const char* item = (const char*)malloc(100 * sizeof(char));
        scanf("%s", item);
        add_front(deque, item);
        printf("Added to front: %s\n", item);
    }
    //在队列后端添加元素
    scanf("%d", &n);
    for (int i = 0; i < n; i++) {
        const char* item = (const char*)malloc(100 * sizeof(char));
        scanf("%s", item);
        add_rear(deque, item);
        printf("Added to rear: %s\n", item);
    }
    //移除并返回队列前端的元素
    const char* front_item = remove_front(deque);
    if (front_item != "None") {
        printf("Removed from front: %s\n", front_item);
    } else {
        printf("Deque is empty\n");
    }
    //移除并返回队列后端的元素
    const char* rear_item = remove_rear(deque);
    if (rear_item != "None") {
        printf("Removed from rear: %s\n", rear_item);
    } else {
        printf("Deque is empty\n");
    }   
    //返回队列前端的元素（不移除）
    const char* peek_front_item = peek_front(deque);
    if (peek_front_item != "None") {
        printf("Peek front: %s\n", peek_front_item);
    } else {
        printf("Deque is empty\n");
    }
    //返回队列中指定位置的元素（不移除）
    int index;
    printf("Enter index to get element at: ");
    scanf("%d", &index);
    const char* get_at_item = get_at(deque, index);
    if (get_at_item != "None") {
        printf("Get at index %d: %s\n", index, get_at_item);
    } else {
        printf("Index out of bounds or Deque is empty\n");
    }
    //返回队列后端的元素（不移除）
    const char* peek_rear_item = peek_rear(deque);
    if (peek_rear_item != "None") {
        printf("Peek rear: %s\n", peek_rear_item);
    } else {
        printf("Deque is empty\n");
    }
    //判断队列是否为空
    if (is_empty(deque)) {
        printf("Deque is empty\n");
    } else {
        printf("Deque is not empty\n");
    }
    //返回队列当前的大小
    printf("Size of deque: %d\n", size(deque));
    //动态调整双端队列的容量
    int new_capacity;
    scanf("%d", &new_capacity);
    resize_deque(deque, new_capacity);
    printf("Resized deque capacity to %d\n", new_capacity);

    //释放内存
    free_deque(deque);

    return 0;
}