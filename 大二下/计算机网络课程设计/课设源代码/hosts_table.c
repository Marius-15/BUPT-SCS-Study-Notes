#include "hosts_table.h"

#include "platform.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define HOSTS_BUCKETS 4096u

typedef struct HostsEntry {
    char *domain;
    uint32_t addr_be;
    struct HostsEntry *next;
} HostsEntry;

struct HostsTable {
    HostsEntry *buckets[HOSTS_BUCKETS];
    unsigned int count;
};

/* 用 malloc 复制字符串。 */
static char *xstrdup(const char *s)
{
    size_t len = strlen(s) + 1;
    char *copy = (char *)malloc(len);

    if (copy != NULL) {
        memcpy(copy, s, len);
    }

    return copy;
}

/* 原地规范化域名：转小写并去掉末尾的点。 */
static void normalize_domain_inplace(char *domain)
{
    size_t len;

    for (char *p = domain; *p != '\0'; ++p) {
        *p = (char)tolower((unsigned char)*p);
    }

    len = strlen(domain);
    while (len > 0 && domain[len - 1] == '.') {
        domain[--len] = '\0';
    }
}

/* 复制并规范化域名。 */
static int normalize_domain_copy(const char *domain,
                                 char *normalized,
                                 size_t normalized_size)
{
    size_t len;

    if (domain == NULL || normalized == NULL || normalized_size == 0) {
        return -1;
    }

    len = strlen(domain);
    if (len == 0 || len >= normalized_size) {
        return -1;
    }

    memcpy(normalized, domain, len + 1);
    normalize_domain_inplace(normalized);
    return normalized[0] == '\0' ? -1 : 0;
}

/* 计算域名哈希桶位置。 */
static unsigned int hash_domain(const char *domain)
{
    unsigned int hash = 2166136261u;

    while (*domain != '\0') {
        hash ^= (unsigned char)*domain++;
        hash *= 16777619u;
    }

    return hash % HOSTS_BUCKETS;
}

/* 插入或更新一条已规范化的域名记录。 */
static int hosts_table_put_normalized(HostsTable *table,
                                      const char *domain,
                                      uint32_t addr_be)
{
    unsigned int bucket = hash_domain(domain);
    HostsEntry *entry;

    for (entry = table->buckets[bucket]; entry != NULL; entry = entry->next) {
        if (strcmp(entry->domain, domain) == 0) {
            entry->addr_be = addr_be;
            return 0;
        }
    }

    entry = (HostsEntry *)calloc(1, sizeof(*entry));
    if (entry == NULL) {
        return -1;
    }

    entry->domain = xstrdup(domain);
    if (entry->domain == NULL) {
        free(entry);
        return -1;
    }

    entry->addr_be = addr_be;
    entry->next = table->buckets[bucket];
    table->buckets[bucket] = entry;
    table->count++;

    return 0;
}

/* 创建空的静态表。 */
HostsTable *hosts_table_create(void)
{
    return (HostsTable *)calloc(1, sizeof(HostsTable));
}

/* 规范化域名并写入 IPv4 映射。 */
int hosts_table_put(HostsTable *table, const char *domain, uint32_t addr_be)
{
    char normalized[256];

    if (table == NULL ||
        normalize_domain_copy(domain, normalized, sizeof(normalized)) != 0) {
        return -1;
    }

    return hosts_table_put_normalized(table, normalized, addr_be);
}

/* 清空静态表中的所有记录。 */
void hosts_table_clear(HostsTable *table)
{
    if (table == NULL) {
        return;
    }

    for (unsigned int i = 0; i < HOSTS_BUCKETS; ++i) {
        HostsEntry *entry = table->buckets[i];

        while (entry != NULL) {
            HostsEntry *next = entry->next;

            free(entry->domain);
            free(entry);
            entry = next;
        }

        table->buckets[i] = NULL;
    }

    table->count = 0;
}

/* 销毁静态表。 */
void hosts_table_destroy(HostsTable *table)
{
    if (table == NULL) {
        return;
    }

    hosts_table_clear(table);
    free(table);
}

/* 从文本文件加载静态规则。 */
int hosts_table_load(HostsTable *table, const char *filename)
{
    FILE *fp;
    char line[1024];
    unsigned int line_no = 0;

    if (table == NULL || filename == NULL) {
        return -1;
    }

    fp = fopen(filename, "r");
    if (fp == NULL) {
        return -1;
    }

    while (fgets(line, sizeof(line), fp) != NULL) {
        char ip[64];
        char domain[256];
        char *comment;
        uint32_t addr_be;

        line_no++;

        comment = strchr(line, '#');
        if (comment != NULL) {
            *comment = '\0';
        }

        if (sscanf(line, "%63s %255s", ip, domain) != 2) {
            continue;
        }

        if (inet_pton(AF_INET, ip, &addr_be) != 1) {
            fprintf(stderr, "skip invalid ip at %s:%u\n", filename, line_no);
            continue;
        }

        if (hosts_table_put(table, domain, addr_be) != 0) {
            fclose(fp);
            return -1;
        }
    }

    fclose(fp);
    return 0;
}

/* 查找域名对应的 IPv4 地址。 */
int hosts_table_lookup(const HostsTable *table,
                       const char *domain,
                       uint32_t *addr_be)
{
    char normalized[256];
    unsigned int bucket;

    if (table == NULL ||
        normalize_domain_copy(domain, normalized, sizeof(normalized)) != 0) {
        return 0;
    }

    bucket = hash_domain(normalized);
    for (HostsEntry *entry = table->buckets[bucket]; entry != NULL;
         entry = entry->next) {
        if (strcmp(entry->domain, normalized) == 0) {
            if (addr_be != NULL) {
                *addr_be = entry->addr_be;
            }
            return 1;
        }
    }

    return 0;
}

/* 删除一条静态规则。 */
int hosts_table_remove(HostsTable *table, const char *domain)
{
    char normalized[256];
    unsigned int bucket;
    HostsEntry **link;

    if (table == NULL ||
        normalize_domain_copy(domain, normalized, sizeof(normalized)) != 0) {
        return 0;
    }

    bucket = hash_domain(normalized);
    for (link = &table->buckets[bucket]; *link != NULL;
         link = &(*link)->next) {
        HostsEntry *entry = *link;

        if (strcmp(entry->domain, normalized) == 0) {
            *link = entry->next;
            free(entry->domain);
            free(entry);
            table->count--;
            return 1;
        }
    }

    return 0;
}

/* 返回当前静态规则数。 */
unsigned int hosts_table_count(const HostsTable *table)
{
    return table == NULL ? 0 : table->count;
}
