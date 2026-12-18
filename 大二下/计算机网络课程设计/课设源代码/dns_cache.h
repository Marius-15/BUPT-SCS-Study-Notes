#ifndef DNSRELAY_DNS_CACHE_H
#define DNSRELAY_DNS_CACHE_H

/* DNS 响应缓存。 */

#include "dns_message.h"

#include <stddef.h>
#include <stdint.h>

/* 默认缓存容量。 */
#define DNS_CACHE_DEFAULT_CAPACITY 256u

/* 不透明缓存类型。 */
typedef struct DnsCache DnsCache;

/* 创建缓存。 */
DnsCache *dns_cache_create(unsigned int capacity);

/* 销毁缓存。 */
void dns_cache_destroy(DnsCache *cache);

/* 清空所有缓存项。 */
void dns_cache_clear(DnsCache *cache);

/* 返回缓存项数量。 */
unsigned int dns_cache_count(const DnsCache *cache);

/* 清理过期项并返回数量。 */
unsigned int dns_cache_cleanup(DnsCache *cache, uint64_t now_ms);

/* 尝试从缓存构造响应，未命中返回 0。 */
size_t dns_cache_lookup_response(DnsCache *cache,
                                 const DnsQuestion *question,
                                 const unsigned char *query,
                                 size_t query_len,
                                 uint16_t response_id,
                                 uint64_t now_ms,
                                 unsigned char *response,
                                 size_t response_size);

/* 写入一条上游响应。 */
int dns_cache_store_response(DnsCache *cache,
                             const DnsQuestion *question,
                             const unsigned char *response,
                             size_t response_len,
                             uint64_t now_ms);

#endif
