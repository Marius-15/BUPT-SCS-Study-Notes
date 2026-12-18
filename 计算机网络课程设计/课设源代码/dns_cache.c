#include "dns_cache.h"

#include <stdlib.h>
#include <string.h>

/* 哈希桶数量。 */
#define DNS_CACHE_BUCKETS 512u

/* 一条缓存记录。 */
typedef struct DnsCacheEntry {
    char qname[256];
    uint16_t qtype;
    uint16_t qclass;
    uint64_t expire_at_ms;
    size_t packet_len;
    unsigned char packet[DNS_MAX_PACKET];
    struct DnsCacheEntry *bucket_next;
    struct DnsCacheEntry *lru_prev;
    struct DnsCacheEntry *lru_next;
} DnsCacheEntry;

/* DNS 缓存状态。 */
struct DnsCache {
    DnsCacheEntry *buckets[DNS_CACHE_BUCKETS];
    DnsCacheEntry *lru_head;
    DnsCacheEntry *lru_tail;
    unsigned int capacity;
    unsigned int count;
};

/* 读取一个 32 位 TTL 字段。 */
static uint32_t dns_read_u32_local(const unsigned char *packet, size_t offset)
{
    return ((uint32_t)packet[offset] << 24) |
           ((uint32_t)packet[offset + 1] << 16) |
           ((uint32_t)packet[offset + 2] << 8) |
           (uint32_t)packet[offset + 3];
}

/* 计算缓存键的哈希值。 */
static unsigned int hash_key(const char *qname, uint16_t qtype, uint16_t qclass)
{
    unsigned int hash = 2166136261u;

    while (*qname != '\0') {
        hash ^= (unsigned char)*qname++;
        hash *= 16777619u;
    }

    hash ^= qtype;
    hash *= 16777619u;
    hash ^= qclass;
    hash *= 16777619u;
    return hash % DNS_CACHE_BUCKETS;
}

/* 判断缓存项是否匹配查询键。 */
static int same_key(const DnsCacheEntry *entry, const DnsQuestion *question)
{
    return strcmp(entry->qname, question->qname) == 0 &&
           entry->qtype == question->qtype &&
           entry->qclass == question->qclass;
}

/* 从 LRU 链中摘下一项。 */
static void lru_detach(DnsCache *cache, DnsCacheEntry *entry)
{
    if (entry->lru_prev != NULL) {
        entry->lru_prev->lru_next = entry->lru_next;
    } else {
        cache->lru_head = entry->lru_next;
    }

    if (entry->lru_next != NULL) {
        entry->lru_next->lru_prev = entry->lru_prev;
    } else {
        cache->lru_tail = entry->lru_prev;
    }

    entry->lru_prev = NULL;
    entry->lru_next = NULL;
}

/* 把一项挂到 LRU 头部。 */
static void lru_attach_front(DnsCache *cache, DnsCacheEntry *entry)
{
    entry->lru_prev = NULL;
    entry->lru_next = cache->lru_head;

    if (cache->lru_head != NULL) {
        cache->lru_head->lru_prev = entry;
    } else {
        cache->lru_tail = entry;
    }

    cache->lru_head = entry;
}

/* 将一项标记为最近使用。 */
static void lru_touch(DnsCache *cache, DnsCacheEntry *entry)
{
    if (cache->lru_head == entry) {
        return;
    }

    lru_detach(cache, entry);
    lru_attach_front(cache, entry);
}

/* 从缓存中删除一项。 */
static void remove_entry(DnsCache *cache,
                         DnsCacheEntry *entry,
                         DnsCacheEntry **bucket_link)
{
    *bucket_link = entry->bucket_next;
    lru_detach(cache, entry);
    free(entry);
    cache->count--;
}

/* 查找缓存项并可返回其桶链位置。 */
static DnsCacheEntry *find_entry(DnsCache *cache,
                                 const DnsQuestion *question,
                                 DnsCacheEntry ***bucket_link_out)
{
    unsigned int bucket;
    DnsCacheEntry **link;

    bucket = hash_key(question->qname, question->qtype, question->qclass);
    link = &cache->buckets[bucket];

    while (*link != NULL) {
        if (same_key(*link, question)) {
            if (bucket_link_out != NULL) {
                *bucket_link_out = link;
            }
            return *link;
        }
        link = &(*link)->bucket_next;
    }

    if (bucket_link_out != NULL) {
        *bucket_link_out = link;
    }
    return NULL;
}

/* 跳过一个 DNS 名字字段。 */
static int skip_name(const unsigned char *packet,
                     size_t length,
                     size_t offset,
                     size_t *next_offset)
{
    while (offset < length) {
        unsigned int label_len = packet[offset];

        if (label_len == 0) {
            *next_offset = offset + 1;
            return 0;
        }

        if ((label_len & 0xc0u) == 0xc0u) {
            if (offset + 1 >= length) {
                return -1;
            }
            *next_offset = offset + 2;
            return 0;
        }

        if ((label_len & 0xc0u) != 0 || label_len > 63 ||
            offset + 1 + label_len > length) {
            return -1;
        }

        offset += 1 + label_len;
    }

    return -1;
}

/* 计算 Answer 段中的最小 TTL。 */
static uint32_t response_min_answer_ttl(const unsigned char *response,
                                        size_t response_len)
{
    DnsQuestion question;
    uint16_t answer_count;
    size_t offset;
    uint32_t min_ttl = 0xffffffffu;

    if (response_len < DNS_HEADER_LEN || dns_is_query(response, response_len)) {
        return 0;
    }

    if ((dns_read_u16(response, 2) & 0x000fu) != DNS_RCODE_NOERROR) {
        return 0;
    }

    if (dns_parse_question(response, response_len, &question) != 0) {
        return 0;
    }

    answer_count = dns_read_u16(response, 6);
    if (answer_count == 0) {
        return 0;
    }

    offset = question.question_end;
    for (uint16_t i = 0; i < answer_count; ++i) {
        uint16_t rdlength;
        uint32_t ttl;

        if (skip_name(response, response_len, offset, &offset) != 0) {
            return 0;
        }

        if (offset + 10 > response_len) {
            return 0;
        }

        ttl = dns_read_u32_local(response, offset + 4);
        rdlength = dns_read_u16(response, offset + 8);
        offset += 10;

        if (offset + rdlength > response_len) {
            return 0;
        }

        if (ttl < min_ttl) {
            min_ttl = ttl;
        }

        offset += rdlength;
    }

    return min_ttl == 0xffffffffu ? 0 : min_ttl;
}

/* 创建缓存。 */
DnsCache *dns_cache_create(unsigned int capacity)
{
    DnsCache *cache;

    if (capacity == 0) {
        return NULL;
    }

    cache = (DnsCache *)calloc(1, sizeof(*cache));
    if (cache != NULL) {
        cache->capacity = capacity;
    }
    return cache;
}

/* 清空所有缓存项。 */
void dns_cache_clear(DnsCache *cache)
{
    if (cache == NULL) {
        return;
    }

    while (cache->lru_tail != NULL) {
        DnsCacheEntry *entry = cache->lru_tail;
        unsigned int bucket = hash_key(entry->qname, entry->qtype, entry->qclass);
        DnsCacheEntry **link = &cache->buckets[bucket];

        while (*link != NULL && *link != entry) {
            link = &(*link)->bucket_next;
        }

        if (*link == entry) {
            remove_entry(cache, entry, link);
        } else {
            break;
        }
    }
}

/* 销毁缓存。 */
void dns_cache_destroy(DnsCache *cache)
{
    if (cache == NULL) {
        return;
    }

    dns_cache_clear(cache);
    free(cache);
}

/* 返回缓存项数量。 */
unsigned int dns_cache_count(const DnsCache *cache)
{
    return cache == NULL ? 0 : cache->count;
}

/* 清理过期缓存项。 */
unsigned int dns_cache_cleanup(DnsCache *cache, uint64_t now_ms)
{
    unsigned int removed = 0;
    DnsCacheEntry *entry;

    if (cache == NULL) {
        return 0;
    }

    entry = cache->lru_head;
    while (entry != NULL) {
        DnsCacheEntry *next = entry->lru_next;

        if (entry->expire_at_ms <= now_ms) {
            unsigned int bucket = hash_key(entry->qname, entry->qtype,
                                           entry->qclass);
            DnsCacheEntry **link = &cache->buckets[bucket];

            while (*link != NULL && *link != entry) {
                link = &(*link)->bucket_next;
            }

            if (*link == entry) {
                remove_entry(cache, entry, link);
                removed++;
            }
        }

        entry = next;
    }

    return removed;
}

/* 若命中则从缓存构造响应。 */
size_t dns_cache_lookup_response(DnsCache *cache,
                                 const DnsQuestion *question,
                                 const unsigned char *query,
                                 size_t query_len,
                                 uint16_t response_id,
                                 uint64_t now_ms,
                                 unsigned char *response,
                                 size_t response_size)
{
    DnsCacheEntry **bucket_link;
    DnsCacheEntry *entry;
    uint16_t flags;

    if (cache == NULL || question == NULL || query == NULL || response == NULL ||
        response_size < DNS_HEADER_LEN) {
        return 0;
    }

    entry = find_entry(cache, question, &bucket_link);
    if (entry == NULL) {
        return 0;
    }

    if (entry->expire_at_ms <= now_ms) {
        remove_entry(cache, entry, bucket_link);
        return 0;
    }

    if (entry->packet_len > response_size) {
        return 0;
    }

    memcpy(response, entry->packet, entry->packet_len);
    dns_write_u16(response, 0, response_id);

    if (query_len >= DNS_HEADER_LEN) {
        flags = dns_read_u16(response, 2);
        flags = (uint16_t)((flags & ~0x0100u) |
                           (dns_read_u16(query, 2) & 0x0100u));
        dns_write_u16(response, 2, flags);
    }

    lru_touch(cache, entry);
    return entry->packet_len;
}

/* 写入一条可缓存的上游响应。 */
int dns_cache_store_response(DnsCache *cache,
                             const DnsQuestion *question,
                             const unsigned char *response,
                             size_t response_len,
                             uint64_t now_ms)
{
    DnsCacheEntry **bucket_link;
    DnsCacheEntry *entry;
    uint32_t ttl_seconds;

    if (cache == NULL || question == NULL || response == NULL ||
        response_len < DNS_HEADER_LEN || response_len > DNS_MAX_PACKET) {
        return -1;
    }

    if (question->qtype != DNS_TYPE_A || question->qclass != DNS_CLASS_IN) {
        return 0;
    }

    ttl_seconds = response_min_answer_ttl(response, response_len);
    if (ttl_seconds == 0) {
        return 0;
    }

    entry = find_entry(cache, question, &bucket_link);
    if (entry == NULL) {
        if (cache->count >= cache->capacity && cache->lru_tail != NULL) {
            DnsCacheEntry *victim = cache->lru_tail;
            unsigned int bucket = hash_key(victim->qname, victim->qtype,
                                           victim->qclass);
            DnsCacheEntry **victim_link = &cache->buckets[bucket];

            while (*victim_link != NULL && *victim_link != victim) {
                victim_link = &(*victim_link)->bucket_next;
            }

            if (*victim_link == victim) {
                remove_entry(cache, victim, victim_link);
            }

            bucket_link = NULL;
            (void)find_entry(cache, question, &bucket_link);
        }

        entry = (DnsCacheEntry *)calloc(1, sizeof(*entry));
        if (entry == NULL) {
            return -1;
        }

        memcpy(entry->qname, question->qname, sizeof(entry->qname));
        entry->qtype = question->qtype;
        entry->qclass = question->qclass;
        entry->bucket_next = *bucket_link;
        *bucket_link = entry;
        lru_attach_front(cache, entry);
        cache->count++;
    } else {
        lru_touch(cache, entry);
    }

    entry->expire_at_ms = now_ms + (uint64_t)ttl_seconds * 1000u;
    entry->packet_len = response_len;
    memcpy(entry->packet, response, response_len);
    return 0;
}
