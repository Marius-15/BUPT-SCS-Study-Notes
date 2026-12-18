#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

// 定义最大字符串长度
#define MAX_ID_LEN 64
#define MAX_NAME_LEN 256
#define LINE_BUF_SIZE 512

// 商品节点结构体
typedef struct Node
{
    char uniq_id[MAX_ID_LEN];
    char *product_name;
    int inventory;
    struct Node *left;
    struct Node *right;
    int height; // 仅用于AVL树
} Node;

// 栈结构（用于非递归遍历）
typedef struct Stack
{
    Node **data;
    int top;
    int capacity;
} Stack;


int max(int a, int b);
int getHeight(Node *node);
Node *createNode(char *id, char *name, int inv);
void freeTree(Node *root);


// 栈操作，用于非递归遍历
Stack *createStack(int capacity)
{
    Stack *s = (Stack *)malloc(sizeof(Stack));
    s->data = (Node **)malloc(sizeof(Node *) * capacity);
    s->top = -1;
    s->capacity = capacity;
    return s;
}

void push(Stack *s, Node *node)
{
    if (s->top < s->capacity - 1)
        s->data[++(s->top)] = node;
}

Node *pop(Stack *s)
{
    if (s->top >= 0)
        return s->data[(s->top)--];
    return NULL;
}

int isStackEmpty(Stack *s)
{
    return s->top == -1;
}

// 普通二叉查找树操作

// BST 插入
Node *bstInsert(Node *root, char *id, char *name, int inv)
{
    if (root == NULL)
        return createNode(id, name, inv);

    int cmp = strcmp(id, root->uniq_id);
    if (cmp < 0)
        root->left = bstInsert(root->left, id, name, inv);
    else if (cmp > 0)
        root->right = bstInsert(root->right, id, name, inv);
    return root;
}

// 查找最小值节点，用于删除
Node *findMin(Node *root)
{
    while (root->left != NULL)
        root = root->left;
    return root;
}

// BST 删除
Node *bstDelete(Node *root, char *id)
{
    if (root == NULL)
        return NULL;

    int cmp = strcmp(id, root->uniq_id);
    if (cmp < 0)
    {
        root->left = bstDelete(root->left, id);
    }
    else if (cmp > 0)
    {
        root->right = bstDelete(root->right, id);
    }
    else
    {
        // 找到节点，开始删除
        //无子节点或只有一个子节点
        if (root->left == NULL)
        {
            Node *temp = root->right;
            free(root->product_name);
            free(root);
            return temp;
        }
        else if (root->right == NULL)
        {
            Node *temp = root->left;
            free(root->product_name);
            free(root);
            return temp;
        }
        // 有两个子节点，找右子树最小值替代
        Node *temp = findMin(root->right);
        strcpy(root->uniq_id, temp->uniq_id);
        free(root->product_name);                        // 释放旧名称
        root->product_name = strdup(temp->product_name); // 复制新名称
        root->inventory = temp->inventory;
        // 删除右子树中的那个最小节点
        root->right = bstDelete(root->right, temp->uniq_id);
    }
    return root;
}

// 非递归中序遍历
void nonRecursiveInOrder(Node *root)
{
    if (root == NULL)
        return;
    Stack *s = createStack(10000);
    Node *curr = root;
    int count = 0;

    printf("Non-Recursive In-Order Traversal (First 100 IDs):\n");
    while (curr != NULL || !isStackEmpty(s))
    {
        while (curr != NULL)
        {
            push(s, curr);
            curr = curr->left;
        }
        curr = pop(s);

        // 打印输出，为避免刷屏，只打印前100个和总数
        if (count < 100)
        {
            printf("[%d] %s\n", count + 1, curr->uniq_id);
        }
        count++;

        curr = curr->right;
    }
    printf("... (Total %d nodes traversed)\n", count);
    free(s->data);
    free(s);
}

// 平衡二叉树操作

// 获取平衡因子
int getBalance(Node *N)
{
    if (N == NULL)
        return 0;
    return getHeight(N->left) - getHeight(N->right);
}

// 右旋
Node *rightRotate(Node *y)
{
    Node *x = y->left;
    Node *T2 = x->right;
    // 旋转
    x->right = y;
    y->left = T2;
    // 更新高度
    y->height = max(getHeight(y->left), getHeight(y->right)) + 1;
    x->height = max(getHeight(x->left), getHeight(x->right)) + 1;
    return x;
}

// 左旋
Node *leftRotate(Node *x)
{
    Node *y = x->right;
    Node *T2 = y->left;
    // 旋转
    y->left = x;
    x->right = T2;
    // 更新高度
    x->height = max(getHeight(x->left), getHeight(x->right)) + 1;
    y->height = max(getHeight(y->left), getHeight(y->right)) + 1;
    return y;
}

// AVL 插入
Node *avlInsert(Node *node, char *id, char *name, int inv)
{
    // 标准BST插入
    if (node == NULL)
        return createNode(id, name, inv);

    int cmp = strcmp(id, node->uniq_id);
    if (cmp < 0)
        node->left = avlInsert(node->left, id, name, inv);
    else if (cmp > 0)
        node->right = avlInsert(node->right, id, name, inv);
    else
        return node;

    // 更新高度
    node->height = 1 + max(getHeight(node->left), getHeight(node->right));

    // 获取平衡因子并检查是否失衡
    int balance = getBalance(node);

    // 四种旋转情况
    // LL Case
    if (balance > 1 && strcmp(id, node->left->uniq_id) < 0)
        return rightRotate(node);
    // RR Case
    if (balance < -1 && strcmp(id, node->right->uniq_id) > 0)
        return leftRotate(node);
    // LR Case
    if (balance > 1 && strcmp(id, node->left->uniq_id) > 0)
    {
        node->left = leftRotate(node->left);
        return rightRotate(node);
    }
    // RL Case
    if (balance < -1 && strcmp(id, node->right->uniq_id) < 0)
    {
        node->right = rightRotate(node->right);
        return leftRotate(node);
    }

    return node;
}

// 统计函数，高度与ASL

// 计算总路径长度，用于算ASL
long long calculateTotalPathLength(Node *root, int depth, int *nodeCount)
{
    if (root == NULL)
        return 0;
    (*nodeCount)++;
    // 当前节点的路径长度 = depth 
    return depth + calculateTotalPathLength(root->left, depth + 1, nodeCount) + calculateTotalPathLength(root->right, depth + 1, nodeCount);
}

// 获取树的高度
int getTreeHeight(Node *root)
{
    if (root == NULL)
        return 0;
    int l = getTreeHeight(root->left);
    int r = getTreeHeight(root->right);
    return (l > r ? l : r) + 1;
}


Node *createNode(char *id, char *name, int inv)
{
    Node *node = (Node *)malloc(sizeof(Node));
    strcpy(node->uniq_id, id);
    node->product_name = strdup(name); // 动态复制字符串
    node->inventory = inv;
    node->left = NULL;
    node->right = NULL;
    node->height = 1;
    return node;
}

int max(int a, int b) { return (a > b) ? a : b; }

int getHeight(Node *node)
{
    if (node == NULL)
        return 0;
    return node->height;
}

// CSV读取帮助函数
void loadData(const char *filename, Node **bstRoot, Node **avlRoot, int buildAvl)
{
    FILE *fp = fopen(filename, "r");
    if (!fp)
    {
        printf("Error: Cannot open file %s\n", filename);
        return;
    }

    char line[LINE_BUF_SIZE];
    fgets(line, LINE_BUF_SIZE, fp); // 跳过表头

    int count = 0;
    clock_t start = clock();

    while (fgets(line, LINE_BUF_SIZE, fp))
    {
        // 移除换行符
        line[strcspn(line, "\n")] = 0;

        char *id = strtok(line, ",");
        char *name = strtok(NULL, ",");
        char *invStr = strtok(NULL, ",");

        // 容错处理
        if (id && name && invStr)
        {
            int inv = atoi(invStr);
            *bstRoot = bstInsert(*bstRoot, id, name, inv);
            if (buildAvl)
            {
                *avlRoot = avlInsert(*avlRoot, id, name, inv);
            }
            count++;
        }
    }

    clock_t end = clock();
    double time_spent = (double)(end - start) / CLOCKS_PER_SEC;

    printf("Loaded %d records from %s.\n", count, filename);
    if (buildAvl)
        printf("Build Time (BST + AVL): %.4f seconds\n", time_spent);
    else
        printf("Build Time (BST only): %.4f seconds\n", time_spent);

    fclose(fp);
}

void processDeletions(const char *filename, Node **bstRoot)
{
    FILE *fp = fopen(filename, "r");
    if (!fp)
    {
        // 严格检查：如果文件打不开，直接报错退出或提示
        printf("Error: Cannot open file '%s'. Please check filename and path.\n", filename);
        return;
    }

    char line[LINE_BUF_SIZE];
    // 假设第一行是表头 "Uniq Id"，跳过它
    fgets(line, LINE_BUF_SIZE, fp);

    int count = 0;
    int successCount = 0; // 统计实际删除成功的个数

    while (fgets(line, LINE_BUF_SIZE, fp))
    {
        // 严格处理换行符
        line[strcspn(line, "\r\n")] = 0;

        // 解析ID 
        char *id = strtok(line, ",");

        if (id && strlen(id) > 0)
        {
            // 在删除前，先查找确认该节点存在
            // 为了验证是否真的删除了，检查删除前后的差异，
            *bstRoot = bstDelete(*bstRoot, id);
            count++;
        }
    }

    printf("Processed %d deletion requests from %s.\n", count, filename);
    fclose(fp);
}

// 打印统计报告
void printStats(char *treeName, Node *root)
{
    if (!root)
    {
        printf("\nStats for %s: Empty Tree\n", treeName);
        return;
    }
    int h = getTreeHeight(root);
    int nodeCount = 0;
    long long totalPath = calculateTotalPathLength(root, 1, &nodeCount);
    double asl = (double)totalPath / nodeCount;

    printf("\n%s Statistics\n", treeName);
    printf("Node Count: %d\n", nodeCount);
    printf("Tree Height: %d\n", h);
    printf("ASL: %.4f\n", asl);

}

// 主函数
int main()
{
    Node *bstRoot = NULL;
    Node *avlRoot = NULL;

    // 读取 10k 数据并构建 BST 和 AVL
    // 同时构建以对比性能
    loadData("marketing_sample_10k_data.csv", &bstRoot, &avlRoot, 1);

    // BST 统计信息
    printStats("BST (Initial)", bstRoot);

    // AVL 统计信息
    printStats("AVL (Balanced)", avlRoot);

    // 非递归中序遍历 BST
    nonRecursiveInOrder(bstRoot);

    // 读取删除列表并删除
    processDeletions("drop sample_1k_data.csv", &bstRoot);

    // 删除后的 BST 统计
    printStats("BST (After Deletion)", bstRoot);

    return 0;
}