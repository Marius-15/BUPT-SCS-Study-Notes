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


//以下是浏览器历史记录的功能实现

//模拟浏览器的访问功能，访问一个新URL，将该URL加入历史记录，如果当前不是最新记录，则清除所有前进历史
void visit(Deque* history, const char* url) {

    if (history->current_index < size(history) - 1) {
        history->rear = (history->front + history->current_index + 1) % history->capacity;
    }

    if (is_full(history)) {
        resize_deque(history, history->capacity * 2);
    }

    add_rear(history, url);
 
    history->current_index = size(history) - 1;
}

//后退一步，返回上一个访问的URL，如果无法后退（位于第一条记录），返回None
const char* back(Deque* history) {
    // 如果无法后退（历史为空或已在最开始），返回 "None"
    if (is_empty(history) || history->current_index <= 0) {
        return "None";
    }
    history->current_index--;
    
    return get_at(history, history->current_index);
}

//前进一步，返回下一个访问的 URL（如果之前后退过）。如果无法前进（位于最新记录），返回 None
const char* forward(Deque* history) {
    if (is_empty(history) || history->current_index >= size(history) - 1) {
        return "None";
    }

    history->current_index++;

    return get_at(history, history->current_index);
}


//返回当前所在的 URL
const char* current(Deque* history) {
    if (is_empty(history) || history->current_index < 0 || history->current_index >= size(history)) {
        return "None";
    }
    
    return get_at(history, history->current_index);
}

//主函数用来测试浏览器历史记录的前进、后退和访问逻辑。
int main() {
    //测试浏览器历史记录的前进、后退和访问逻辑

    //创建浏览器历史记录双端队列
    Deque* history = create_deque(10);
    history->current_index = -1; 
    //访问新URL
    int n_urls;
    scanf("%d", &n_urls);
    for (int i = 0; i < n_urls; i++) {
        const char* url = (const char*)malloc(100 * sizeof(char));
        scanf("%s", url);
        visit(history, url);
        printf("Visited URL: %s\n", url);
    }
    //后退一步，返回上一个访问的URL，如果无法后退（位于第一条记录），返回None
    const char* back_url = back(history);
    printf("Back URL: %s\n", back_url);
    //前进一步，返回下一个访问的 URL（如果之前后退过）。如果无法前进（位于最新记录），返回 None
    const char* forward_url = forward(history);
    printf("Forward URL: %s\n", forward_url);
    //访问新URL，清除所有前进历史
    const char* new_url = (const char*)malloc(100 * sizeof(char));
    scanf("%s", new_url);
    visit(history, new_url);
    printf("Visited new URL: %s\n", new_url);
    //返回当前所在的 URL
    const char* current_url = current(history);
    printf("Current URL: %s\n", current_url);

    //释放内存
    free_deque(history);

    return 0;
}