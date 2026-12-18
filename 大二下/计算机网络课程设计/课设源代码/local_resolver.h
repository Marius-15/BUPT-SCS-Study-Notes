#ifndef DNSRELAY_LOCAL_RESOLVER_H
#define DNSRELAY_LOCAL_RESOLVER_H

#include "dns_cache.h"
#include "dns_message.h"
#include "hosts_table.h"

#include <stddef.h>
#include <stdint.h>

typedef enum {
    LOCAL_RESOLVE_MISS = 0,
    LOCAL_RESOLVE_HIT,
    LOCAL_RESOLVE_BLOCKED,
    LOCAL_RESOLVE_NOANSWER,
    LOCAL_RESOLVE_CACHED
} LocalResolveStatus;

typedef struct {
    LocalResolveStatus status;
    uint32_t addr_be;
    size_t response_len;
    unsigned char response[DNS_MAX_PACKET];
} LocalResolveResult;

LocalResolveResult local_resolver_lookup(const HostsTable *hosts,
                                         DnsCache *cache,
                                         const unsigned char *query,
                                         size_t query_len,
                                         const DnsQuestion *question,
                                         uint16_t response_id,
                                         uint64_t now_ms);

#endif
