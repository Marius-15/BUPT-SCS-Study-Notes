#include "dns_message.h"

#include <ctype.h>
#include <string.h>

/* 读取一个 16 位网络字节序字段。 */
uint16_t dns_read_u16(const unsigned char *packet, size_t offset)
{
    return (uint16_t)((packet[offset] << 8) | packet[offset + 1]);
}

/* 写入一个 16 位网络字节序字段。 */
void dns_write_u16(unsigned char *packet, size_t offset, uint16_t value)
{
    packet[offset] = (unsigned char)((value >> 8) & 0xffu);
    packet[offset + 1] = (unsigned char)(value & 0xffu);
}

/* 写入一个 32 位网络字节序字段。 */
void dns_write_u32(unsigned char *packet, size_t offset, uint32_t value)
{
    packet[offset] = (unsigned char)((value >> 24) & 0xffu);
    packet[offset + 1] = (unsigned char)((value >> 16) & 0xffu);
    packet[offset + 2] = (unsigned char)((value >> 8) & 0xffu);
    packet[offset + 3] = (unsigned char)(value & 0xffu);
}

/* 判断报文是否为查询报。 */
int dns_is_query(const unsigned char *packet, size_t length)
{
    if (length < DNS_HEADER_LEN) {
        return 0;
    }

    return (packet[2] & 0x80u) == 0;
}

/* 将域名转为小写。 */
static void lower_ascii(char *s)
{
    for (; *s != '\0'; ++s) {
        *s = (char)tolower((unsigned char)*s);
    }
}

/* 解析 Question 段并得到规范化域名。 */
int dns_parse_question(const unsigned char *packet,
                       size_t length,
                       DnsQuestion *question)
{
    size_t offset = DNS_HEADER_LEN;
    size_t out = 0;
    uint16_t qdcount;

    if (length < DNS_HEADER_LEN || question == NULL) {
        return -1;
    }

    qdcount = dns_read_u16(packet, 4);
    if (qdcount != 1) {
        return -1;
    }

    while (offset < length) {
        unsigned int label_len = packet[offset++];

        if (label_len == 0) {
            break;
        }

        if ((label_len & 0xc0u) != 0 || label_len > 63 ||
            offset + label_len > length) {
            return -1;
        }

        if (out != 0) {
            if (out + 1 >= sizeof(question->qname)) {
                return -1;
            }
            question->qname[out++] = '.';
        }

        if (out + label_len >= sizeof(question->qname)) {
            return -1;
        }

        memcpy(question->qname + out, packet + offset, label_len);
        out += label_len;
        offset += label_len;
    }

    if (offset >= length || offset + 4 > length || out == 0) {
        return -1;
    }

    question->qname[out] = '\0';
    lower_ascii(question->qname);
    question->qtype = dns_read_u16(packet, offset);
    question->qclass = dns_read_u16(packet, offset + 2);
    question->question_end = offset + 4;

    return 0;
}

/* 生成响应报文标志位。 */
static uint16_t response_flags(const unsigned char *query, int rcode)
{
    uint16_t req_flags = dns_read_u16(query, 2);
    uint16_t flags = 0x8000u;

    flags |= req_flags & 0x7800u;
    flags |= req_flags & 0x0100u;
    flags |= 0x0480u;
    flags |= (uint16_t)(rcode & 0x0f);

    return flags;
}

/* 构造仅含头部的错误响应。 */
size_t dns_build_header_only_response(const unsigned char *query,
                                      size_t query_len,
                                      int rcode,
                                      unsigned char *response,
                                      size_t response_size)
{
    if (query_len < DNS_HEADER_LEN || response_size < DNS_HEADER_LEN) {
        return 0;
    }

    memcpy(response, query, DNS_HEADER_LEN);
    dns_write_u16(response, 2, response_flags(query, rcode));
    dns_write_u16(response, 4, 0);
    dns_write_u16(response, 6, 0);
    dns_write_u16(response, 8, 0);
    dns_write_u16(response, 10, 0);

    return DNS_HEADER_LEN;
}

/* 复制头部和 Question 段到响应缓冲区。 */
static size_t copy_response_header_and_question(const unsigned char *query,
                                                size_t query_len,
                                                const DnsQuestion *question,
                                                int rcode,
                                                uint16_t answer_count,
                                                unsigned char *response,
                                                size_t response_size)
{
    size_t question_len;

    if (query_len < DNS_HEADER_LEN || question == NULL ||
        question->question_end > query_len ||
        question->question_end > response_size) {
        return 0;
    }

    question_len = question->question_end - DNS_HEADER_LEN;
    memcpy(response, query, DNS_HEADER_LEN);
    memcpy(response + DNS_HEADER_LEN, query + DNS_HEADER_LEN, question_len);

    dns_write_u16(response, 2, response_flags(query, rcode));
    dns_write_u16(response, 4, 1);
    dns_write_u16(response, 6, answer_count);
    dns_write_u16(response, 8, 0);
    dns_write_u16(response, 10, 0);

    return question->question_end;
}

/* 构造带原始 Question 的错误响应。 */
size_t dns_build_error_response(const unsigned char *query,
                                size_t query_len,
                                const DnsQuestion *question,
                                int rcode,
                                unsigned char *response,
                                size_t response_size)
{
    return copy_response_header_and_question(query, query_len, question, rcode,
                                             0, response, response_size);
}

/* 构造一条本地 A 记录响应。 */
size_t dns_build_a_response(const unsigned char *query,
                            size_t query_len,
                            const DnsQuestion *question,
                            uint32_t addr_be,
                            unsigned char *response,
                            size_t response_size)
{
    size_t offset = copy_response_header_and_question(query, query_len,
                                                      question,
                                                      DNS_RCODE_NOERROR, 1,
                                                      response, response_size);

    if (offset == 0 || offset + 16 > response_size) {
        return 0;
    }

    response[offset++] = 0xc0u;
    response[offset++] = 0x0cu;
    dns_write_u16(response, offset, DNS_TYPE_A);
    offset += 2;
    dns_write_u16(response, offset, DNS_CLASS_IN);
    offset += 2;
    dns_write_u32(response, offset, 60);
    offset += 4;
    dns_write_u16(response, offset, 4);
    offset += 2;
    memcpy(response + offset, &addr_be, 4);
    offset += 4;

    return offset;
}
