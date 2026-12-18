#include "local_resolver.h"

/* 先走本地规则，再查缓存，最后再考虑上游转发。 */
LocalResolveResult local_resolver_lookup(const HostsTable *hosts,
                                         DnsCache *cache,
                                         const unsigned char *query,
                                         size_t query_len,
                                         const DnsQuestion *question,
                                         uint16_t response_id,
                                         uint64_t now_ms)
{
    LocalResolveResult result = {LOCAL_RESOLVE_MISS, 0, 0, {0}};

    if (question == NULL) {
        return result;
    }

    if (hosts != NULL && hosts_table_lookup(hosts, question->qname,
                                            &result.addr_be)) {
        if (result.addr_be == 0) {
            result.status = LOCAL_RESOLVE_BLOCKED;
        } else if (question->qtype == DNS_TYPE_A &&
                   question->qclass == DNS_CLASS_IN) {
            result.status = LOCAL_RESOLVE_HIT;
        } else {
            result.status = LOCAL_RESOLVE_NOANSWER;
        }
        return result;
    }

    if (question->qtype != DNS_TYPE_A || question->qclass != DNS_CLASS_IN) {
        return result;
    }

    result.response_len = dns_cache_lookup_response(cache, question, query,
                                                    query_len, response_id,
                                                    now_ms, result.response,
                                                    sizeof(result.response));
    if (result.response_len != 0) {
        result.status = LOCAL_RESOLVE_CACHED;
    }

    return result;
}
