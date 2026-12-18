#include "id_map.h"

#include <string.h>

/* 重置整张 ID 映射表。 */
void id_map_init(IdMap *map)
{
    memset(map, 0, sizeof(*map));
    map->next_id = 1;
}

/* 分配上游 ID 并保存客户端上下文。 */
int id_map_allocate(IdMap *map,
                    uint16_t client_id,
                    const struct sockaddr_storage *client_addr,
                    socklen_t client_len,
                    const char *qname,
                    uint64_t now_ms,
                    uint16_t *upstream_id)
{
    if (map->active_count >= 65535u) {
        return -1;
    }

    for (unsigned int tries = 0; tries < 65535u; ++tries) {
        uint16_t id = map->next_id++;
        IdMapEntry *entry = &map->entries[id];

        if (id == 0) {
            id = map->next_id++;
            entry = &map->entries[id];
        }

        if (!entry->active) {
            memset(entry, 0, sizeof(*entry));
            entry->active = 1;
            entry->client_id = client_id;
            entry->upstream_id = id;
            entry->expire_at_ms = now_ms + ID_MAP_TIMEOUT_MS;
            entry->client_addr = *client_addr;
            entry->client_len = client_len;

            if (qname != NULL) {
                strncpy(entry->qname, qname, sizeof(entry->qname) - 1);
            }

            map->active_count++;
            *upstream_id = id;
            return 0;
        }
    }

    return -1;
}

/* 按上游 ID 查找映射。 */
IdMapEntry *id_map_get(IdMap *map, uint16_t upstream_id)
{
    IdMapEntry *entry = &map->entries[upstream_id];

    return entry->active ? entry : NULL;
}

/* 删除一条映射。 */
void id_map_remove(IdMap *map, uint16_t upstream_id)
{
    IdMapEntry *entry = &map->entries[upstream_id];

    if (entry->active) {
        memset(entry, 0, sizeof(*entry));
        map->active_count--;
    }
}

/* 清理超时映射。 */
unsigned int id_map_cleanup(IdMap *map, uint64_t now_ms)
{
    unsigned int removed = 0;
    unsigned int remaining = map->active_count;

    if (remaining == 0) {
        return 0;
    }

    for (unsigned int i = 0; i < 65536u && remaining != 0; ++i) {
        if (map->entries[i].active) {
            remaining--;
        }

        if (map->entries[i].active && map->entries[i].expire_at_ms <= now_ms) {
            id_map_remove(map, (uint16_t)i);
            removed++;
        }
    }

    return removed;
}
