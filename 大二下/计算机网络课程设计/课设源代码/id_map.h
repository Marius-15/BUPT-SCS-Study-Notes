#ifndef DNSRELAY_ID_MAP_H
#define DNSRELAY_ID_MAP_H

/* 客户端 ID 到上游 ID 的映射。 */

#include "platform.h"

#include <stdint.h>

/* 待完成请求超时时间。 */
#define ID_MAP_TIMEOUT_MS 5000u

/* 一条待完成请求。 */
typedef struct {
    int active;
    uint16_t client_id;
    uint16_t upstream_id;
    uint64_t expire_at_ms;
    struct sockaddr_storage client_addr;
    socklen_t client_len;
    char qname[256];
} IdMapEntry;

/* 固定大小的 DNS ID 映射表。 */
typedef struct {
    IdMapEntry entries[65536];
    uint16_t next_id;
    unsigned int active_count;
} IdMap;

/* 重置映射表。 */
void id_map_init(IdMap *map);

/* 分配一个上游 ID。 */
int id_map_allocate(IdMap *map,
                    uint16_t client_id,
                    const struct sockaddr_storage *client_addr,
                    socklen_t client_len,
                    const char *qname,
                    uint64_t now_ms,
                    uint16_t *upstream_id);

/* 按上游 ID 查找映射。 */
IdMapEntry *id_map_get(IdMap *map, uint16_t upstream_id);

/* 删除一条映射。 */
void id_map_remove(IdMap *map, uint16_t upstream_id);

/* 清理超时映射并返回数量。 */
unsigned int id_map_cleanup(IdMap *map, uint64_t now_ms);

#endif
