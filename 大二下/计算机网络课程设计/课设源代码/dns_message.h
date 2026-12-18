#ifndef DNSRELAY_DNS_MESSAGE_H
#define DNSRELAY_DNS_MESSAGE_H

#include <stddef.h>
#include <stdint.h>

/* DNS 头部固定长度。 */
#define DNS_HEADER_LEN 12

/* 标准 UDP DNS 端口。 */
#define DNS_PORT 53

/* 传统 UDP DNS 报文大小上限。 */
#define DNS_MAX_PACKET 512

/* 课程设计只关注 A/IN 查询。 */
#define DNS_TYPE_A 1
#define DNS_CLASS_IN 1

/* 常用 DNS 响应码。 */
#define DNS_RCODE_NOERROR 0
#define DNS_RCODE_FORMERR 1
#define DNS_RCODE_SERVFAIL 2
#define DNS_RCODE_NXDOMAIN 3

typedef struct {
    char qname[256];
    uint16_t qtype;
    uint16_t qclass;
    size_t question_end;
} DnsQuestion;

uint16_t dns_read_u16(const unsigned char *packet, size_t offset);
void dns_write_u16(unsigned char *packet, size_t offset, uint16_t value);
void dns_write_u32(unsigned char *packet, size_t offset, uint32_t value);
int dns_is_query(const unsigned char *packet, size_t length);

int dns_parse_question(const unsigned char *packet,
                       size_t length,
                       DnsQuestion *question);

size_t dns_build_header_only_response(const unsigned char *query,
                                      size_t query_len,
                                      int rcode,
                                      unsigned char *response,
                                      size_t response_size);

size_t dns_build_error_response(const unsigned char *query,
                                size_t query_len,
                                const DnsQuestion *question,
                                int rcode,
                                unsigned char *response,
                                size_t response_size);

size_t dns_build_a_response(const unsigned char *query,
                            size_t query_len,
                            const DnsQuestion *question,
                            uint32_t addr_be,
                            unsigned char *response,
                            size_t response_size);

#endif
