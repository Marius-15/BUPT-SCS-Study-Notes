#ifndef DNSRELAY_HOSTS_TABLE_H
#define DNSRELAY_HOSTS_TABLE_H

#include <stdint.h>

typedef struct HostsTable HostsTable;

HostsTable *hosts_table_create(void);
int hosts_table_put(HostsTable *table, const char *domain, uint32_t addr_be);
void hosts_table_destroy(HostsTable *table);
void hosts_table_clear(HostsTable *table);
int hosts_table_load(HostsTable *table, const char *filename);
int hosts_table_lookup(const HostsTable *table,
                       const char *domain,
                       uint32_t *addr_be);
int hosts_table_remove(HostsTable *table, const char *domain);
unsigned int hosts_table_count(const HostsTable *table);

#endif
