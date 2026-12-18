#include "logging.h"

#include <stdarg.h>
#include <stdio.h>
#include <time.h>

/* 打印简短时间戳前缀。 */
static void print_timestamp(void)
{
    time_t now = time(NULL);
    struct tm *tm_info = localtime(&now);

    if (tm_info != NULL) {
        printf("%02d:%02d:%02d ", tm_info->tm_hour, tm_info->tm_min,
               tm_info->tm_sec);
    }
}

/* 记录一条查询级别日志。 */
void log_query(Logger *logger,
               const char *client_ip,
               const char *domain,
               const char *action)
{
    if (logger == NULL || logger->level <= 0) {
        return;
    }

    print_timestamp();
    printf("#%lu %-15s %-40s", ++logger->serial, client_ip, domain);

    if (logger->level >= 2 && action != NULL && action[0] != '\0') {
        printf(" %s", action);
    }

    printf("\n");
    fflush(stdout);
}

/* 记录一条详细调试日志。 */
void log_verbose(Logger *logger, const char *fmt, ...)
{
    va_list args;

    if (logger == NULL || logger->level < 2) {
        return;
    }

    print_timestamp();
    printf("  ");

    va_start(args, fmt);
    vprintf(fmt, args);
    va_end(args);

    printf("\n");
    fflush(stdout);
}
