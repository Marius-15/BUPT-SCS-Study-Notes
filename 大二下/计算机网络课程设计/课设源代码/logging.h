#ifndef DNSRELAY_LOGGING_H
#define DNSRELAY_LOGGING_H

/* 调试日志接口。 */

/* 日志状态。 */
typedef struct {
    int level;
    unsigned long serial;
} Logger;

/* 记录一条查询事件日志。 */
void log_query(Logger *logger,
               const char *client_ip,
               const char *domain,
               const char *action);

/* 记录一条详细内部日志。 */
void log_verbose(Logger *logger, const char *fmt, ...);

#endif
