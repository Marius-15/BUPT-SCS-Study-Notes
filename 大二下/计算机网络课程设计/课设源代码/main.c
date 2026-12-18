#include "dns_cache.h"
#include "dns_message.h"
#include "hosts_table.h"
#include "id_map.h"
#include "local_resolver.h"
#include "logging.h"
#include "platform.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define DEFAULT_DNS_SERVER "10.3.9.5"

#define DEFAULT_TABLE_FILE "dnsrelay.txt"

/* 解析后的命令行参数。 */
typedef struct {
    int debug_level;
    unsigned short listen_port;
    const char *dns_server;
    const char *table_file;
} Config;

/* 打印命令行用法。 */
static void print_usage(const char *program)
{
    fprintf(stderr,
            "Usage: %s [-d|-dd] [-p port] [dns-server-ipaddr] [filename]\n",
            program);
}

/* 解析命令行参数。 */
static int parse_args(int argc, char **argv, Config *config)
{
    int positional = 0;

    config->debug_level = 0;
    config->listen_port = DNS_PORT;
    config->dns_server = DEFAULT_DNS_SERVER;
    config->table_file = DEFAULT_TABLE_FILE;

    for (int i = 1; i < argc; ++i) {
        if (strcmp(argv[i], "-d") == 0) {
            config->debug_level = 1;
        } else if (strcmp(argv[i], "-dd") == 0) {
            config->debug_level = 2;
        } else if (strcmp(argv[i], "-p") == 0) {
            long port;

            if (++i >= argc) {
                return -1;
            }

            port = strtol(argv[i], NULL, 10);
            if (port <= 0 || port > 65535) {
                return -1;
            }

            config->listen_port = (unsigned short)port;
        } else if (argv[i][0] == '-') {
            return -1;
        } else if (positional == 0) {
            config->dns_server = argv[i];
            positional++;
        } else if (positional == 1) {
            config->table_file = argv[i];
            positional++;
        } else {
            return -1;
        }
    }

    return 0;
}

/* 创建本地监听 socket。 */
static socket_t make_udp_socket(unsigned short listen_port)
{
    socket_t sock = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    struct sockaddr_in local_addr;

    if (sock == SOCKET_INVALID) {
        fprintf(stderr, "socket: %s\n", platform_socket_error());
        return SOCKET_INVALID;
    }

#ifdef _WIN32
    {
        BOOL exclusive = TRUE;

        if (setsockopt(sock, SOL_SOCKET, SO_EXCLUSIVEADDRUSE,
                       (const char *)&exclusive,
                       (int)sizeof(exclusive)) != 0) {
            fprintf(stderr, "set exclusive bind on port %u: %s\n", listen_port,
                    platform_socket_error());
            socket_close(sock);
            return SOCKET_INVALID;
        }
    }
#endif

    memset(&local_addr, 0, sizeof(local_addr));
    local_addr.sin_family = AF_INET;
    local_addr.sin_port = htons(listen_port);
    local_addr.sin_addr.s_addr = htonl(INADDR_ANY);

    if (bind(sock, (struct sockaddr *)&local_addr, sizeof(local_addr)) < 0) {
        fprintf(stderr, "bind port %u: %s\n", listen_port,
                platform_socket_error());
        socket_close(sock);
        return SOCKET_INVALID;
    }

    return sock;
}

/* 创建与上游通信的独立 UDP socket。 */
static socket_t make_upstream_socket(void)
{
    socket_t sock = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);

    if (sock == SOCKET_INVALID) {
        fprintf(stderr, "upstream socket: %s\n", platform_socket_error());
    }

    return sock;
}

/* 解析上游 IPv4 地址。 */
static int make_upstream_addr(const char *ip, struct sockaddr_in *addr)
{
    memset(addr, 0, sizeof(*addr));
    addr->sin_family = AF_INET;
    addr->sin_port = htons(DNS_PORT);

    return inet_pton(AF_INET, ip, &addr->sin_addr) == 1 ? 0 : -1;
}

/* 判断报文是否来自配置的上游 DNS。 */
static int is_from_upstream(const struct sockaddr_storage *from,
                            const struct sockaddr_in *upstream)
{
    const struct sockaddr_in *addr4;

    if (from->ss_family != AF_INET) {
        return 0;
    }

    addr4 = (const struct sockaddr_in *)from;
    return addr4->sin_port == upstream->sin_port &&
           addr4->sin_addr.s_addr == upstream->sin_addr.s_addr;
}

/* 发送一个完整的 UDP 报文。 */
static int send_packet(socket_t sock,
                       const unsigned char *packet,
                       size_t length,
                       const struct sockaddr *addr,
                       socklen_t addr_len)
{
    int sent = sendto(sock, (const char *)packet, (int)length, 0, addr,
                      addr_len);

    return sent == (int)length ? 0 : -1;
}

/* 还原一条上游响应并转发给客户端。 */
static void handle_upstream_response(socket_t client_sock,
                                     DnsCache *cache,
                                     IdMap *id_map,
                                     Logger *logger,
                                     unsigned char *packet,
                                     size_t length)
{
    DnsQuestion question;
    uint16_t upstream_id;
    IdMapEntry *entry;

    if (length < DNS_HEADER_LEN) {
        return;
    }

    upstream_id = dns_read_u16(packet, 0);
    entry = id_map_get(id_map, upstream_id);
    if (entry == NULL) {
        log_verbose(logger, "drop late upstream response id=%u", upstream_id);
        return;
    }

    dns_write_u16(packet, 0, entry->client_id);
    if (send_packet(client_sock, packet, length,
                    (struct sockaddr *)&entry->client_addr,
                    entry->client_len) != 0) {
        log_verbose(logger, "send client response failed: %s",
                    platform_socket_error());
    } else {
        log_verbose(logger,
                    "relay response upstream-id=%u client-id=%u q=%s bytes=%u",
                    upstream_id, entry->client_id, entry->qname,
                    (unsigned int)length);
    }

    if (dns_parse_question(packet, length, &question) == 0 &&
        dns_cache_store_response(cache, &question, packet, length,
                                 platform_now_ms()) != 0) {
        log_verbose(logger, "cache store failed for q=%s", question.qname);
    }

    id_map_remove(id_map, upstream_id);
}

/* 构造并发送带 Question 的错误响应。 */
static void send_error_to_client(socket_t sock,
                                 const unsigned char *query,
                                 size_t query_len,
                                 const DnsQuestion *question,
                                 int rcode,
                                 uint16_t response_id,
                                 const struct sockaddr_storage *client_addr,
                                 socklen_t client_len)
{
    unsigned char response[DNS_MAX_PACKET];
    size_t len = dns_build_error_response(query, query_len, question, rcode,
                                          response, sizeof(response));

    if (len != 0) {
        dns_write_u16(response, 0, response_id);
        send_packet(sock, response, len, (const struct sockaddr *)client_addr,
                    client_len);
    }
}

/* 构造并发送最小错误响应。 */
static void send_header_only_error_to_client(socket_t sock,
                                             const unsigned char *query,
                                             size_t query_len,
                                             int rcode,
                                             const struct sockaddr_storage *client_addr,
                                             socklen_t client_len)
{
    unsigned char response[DNS_MAX_PACKET];
    size_t len = dns_build_header_only_response(query, query_len, rcode,
                                                response, sizeof(response));

    if (len != 0) {
        send_packet(sock, response, len, (const struct sockaddr *)client_addr,
                    client_len);
    }
}

/* 处理一条客户端 DNS 查询。 */
static void handle_client_query(socket_t client_sock,
                                socket_t upstream_sock,
                                const HostsTable *hosts,
                                DnsCache *cache,
                                IdMap *id_map,
                                Logger *logger,
                                const struct sockaddr_in *upstream,
                                unsigned char *packet,
                                size_t length,
                                const struct sockaddr_storage *client_addr,
                                socklen_t client_len)
{
    DnsQuestion question;
    uint16_t client_id;
    LocalResolveResult local_result;
    char client_ip[64];

    platform_addr_to_string(client_addr, client_ip, sizeof(client_ip));

    if (!dns_is_query(packet, length)) {
        return;
    }

    if (dns_parse_question(packet, length, &question) != 0) {
        send_header_only_error_to_client(client_sock, packet, length,
                                         DNS_RCODE_FORMERR, client_addr,
                                         client_len);
        log_query(logger, client_ip, "<malformed>", "formerr");
        return;
    }

    client_id = dns_read_u16(packet, 0);

    local_result = local_resolver_lookup(hosts, cache, packet, length,
                                         &question, client_id,
                                         platform_now_ms());
    if (local_result.status != LOCAL_RESOLVE_MISS) {
        unsigned char response[DNS_MAX_PACKET];
        size_t response_len;

        if (local_result.status == LOCAL_RESOLVE_CACHED) {
            response_len = local_result.response_len;
            memcpy(response, local_result.response, response_len);
            log_query(logger, client_ip, question.qname, "cache-hit");
        } else if (local_result.status == LOCAL_RESOLVE_BLOCKED) {
            response_len = dns_build_error_response(packet, length, &question,
                                                    DNS_RCODE_NXDOMAIN,
                                                    response, sizeof(response));
            log_query(logger, client_ip, question.qname, "blocked");
        } else if (local_result.status == LOCAL_RESOLVE_NOANSWER) {
            response_len = dns_build_error_response(packet, length, &question,
                                                    DNS_RCODE_NOERROR,
                                                    response, sizeof(response));
            log_query(logger, client_ip, question.qname, "local-noanswer");
        } else {
            response_len = dns_build_a_response(packet, length, &question,
                                                local_result.addr_be, response,
                                                sizeof(response));
            log_query(logger, client_ip, question.qname, "local-answer");
        }

        if (response_len != 0 &&
            send_packet(client_sock, response, response_len,
                        (const struct sockaddr *)client_addr,
                        client_len) != 0) {
            log_verbose(logger, "send local response failed: %s",
                        platform_socket_error());
        }
        return;
    }

    {
        uint16_t upstream_id;

        if (id_map_allocate(id_map, client_id, client_addr, client_len,
                            question.qname, platform_now_ms(),
                            &upstream_id) != 0) {
            send_error_to_client(client_sock, packet, length, &question,
                                 DNS_RCODE_SERVFAIL, client_id, client_addr,
                                 client_len);
            log_query(logger, client_ip, question.qname, "mapping-full");
            return;
        }

        dns_write_u16(packet, 0, upstream_id);
        if (send_packet(upstream_sock, packet, length,
                        (const struct sockaddr *)upstream,
                        sizeof(*upstream)) != 0) {
            id_map_remove(id_map, upstream_id);
            dns_write_u16(packet, 0, client_id);
            send_error_to_client(client_sock, packet, length, &question,
                                 DNS_RCODE_SERVFAIL, client_id, client_addr,
                                 client_len);
            log_query(logger, client_ip, question.qname, "upstream-send-fail");
            return;
        }

        log_query(logger, client_ip, question.qname, "forward");
        log_verbose(logger, "client-id=%u upstream-id=%u bytes=%u", client_id,
                    upstream_id, (unsigned int)length);
    }
}

/* 程序入口。 */
int main(int argc, char **argv)
{
    Config config;
    HostsTable *hosts = NULL;
    DnsCache *cache = NULL;
    static IdMap id_map;
    Logger logger;
    struct sockaddr_in upstream;
    socket_t client_sock;
    socket_t upstream_sock;

    if (parse_args(argc, argv, &config) != 0) {
        print_usage(argv[0]);
        return 2;
    }

    if (platform_socket_startup() != 0) {
        fprintf(stderr, "failed to initialize socket library\n");
        return 1;
    }

    if (make_upstream_addr(config.dns_server, &upstream) != 0) {
        fprintf(stderr, "invalid upstream DNS server: %s\n", config.dns_server);
        platform_socket_cleanup();
        return 2;
    }

    hosts = hosts_table_create();
    if (hosts == NULL || hosts_table_load(hosts, config.table_file) != 0) {
        fprintf(stderr, "failed to load domain table: %s\n", config.table_file);
        hosts_table_destroy(hosts);
        platform_socket_cleanup();
        return 1;
    }

    cache = dns_cache_create(DNS_CACHE_DEFAULT_CAPACITY);
    if (cache == NULL) {
        fprintf(stderr, "failed to create DNS cache\n");
        hosts_table_destroy(hosts);
        platform_socket_cleanup();
        return 1;
    }

    client_sock = make_udp_socket(config.listen_port);
    if (client_sock == SOCKET_INVALID) {
        dns_cache_destroy(cache);
        hosts_table_destroy(hosts);
        platform_socket_cleanup();
        return 1;
    }

    upstream_sock = make_upstream_socket();
    if (upstream_sock == SOCKET_INVALID) {
        socket_close(client_sock);
        dns_cache_destroy(cache);
        hosts_table_destroy(hosts);
        platform_socket_cleanup();
        return 1;
    }

    id_map_init(&id_map);
    logger.level = config.debug_level;
    logger.serial = 0;

    log_verbose(&logger,
                "listening on 0.0.0.0:%u, upstream=%s, table=%s (%u items), cache=%u",
                config.listen_port, config.dns_server, config.table_file,
                hosts_table_count(hosts), dns_cache_count(cache));

    for (;;) {
        fd_set readfds;
        struct timeval timeout;
        int ready;

        FD_ZERO(&readfds);
        FD_SET(client_sock, &readfds);
        FD_SET(upstream_sock, &readfds);
        timeout.tv_sec = 1;
        timeout.tv_usec = 0;

        ready = select((int)(client_sock > upstream_sock ? client_sock
                                                        : upstream_sock) + 1,
                       &readfds, NULL, NULL, &timeout);
        if (ready < 0) {
            fprintf(stderr, "select: %s\n", platform_socket_error());
            break;
        }

        {
            unsigned int expired = id_map_cleanup(&id_map, platform_now_ms());
            unsigned int cached_expired = dns_cache_cleanup(cache,
                                                            platform_now_ms());

            if (expired != 0) {
                log_verbose(&logger, "cleaned up %u expired pending request(s)",
                            expired);
            }

            if (cached_expired != 0) {
                log_verbose(&logger, "cleaned up %u expired cache entr(y/ies)",
                            cached_expired);
            }
        }

        if (ready > 0 && FD_ISSET(client_sock, &readfds)) {
            unsigned char packet[DNS_MAX_PACKET];
            struct sockaddr_storage from;
            socklen_t from_len = sizeof(from);
            int received = recvfrom(client_sock, (char *)packet,
                                    sizeof(packet), 0,
                                    (struct sockaddr *)&from, &from_len);

            if (received <= 0) {
                continue;
            }

            handle_client_query(client_sock, upstream_sock, hosts, cache,
                                &id_map, &logger, &upstream, packet,
                                (size_t)received, &from, from_len);
        }

        if (ready > 0 && FD_ISSET(upstream_sock, &readfds)) {
            unsigned char packet[DNS_MAX_PACKET];
            struct sockaddr_storage from;
            socklen_t from_len = sizeof(from);
            int received = recvfrom(upstream_sock, (char *)packet,
                                    sizeof(packet), 0,
                                    (struct sockaddr *)&from, &from_len);

            if (received > 0 && is_from_upstream(&from, &upstream)) {
                handle_upstream_response(client_sock, cache, &id_map, &logger,
                                         packet, (size_t)received);
            }
        }
    }

    socket_close(upstream_sock);
    socket_close(client_sock);
    dns_cache_destroy(cache);
    hosts_table_destroy(hosts);
    platform_socket_cleanup();
    return 0;
}
