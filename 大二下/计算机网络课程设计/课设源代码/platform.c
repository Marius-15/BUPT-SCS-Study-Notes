#include "platform.h"

#include <stdio.h>
#include <string.h>

/* 初始化 socket 运行环境。 */
int platform_socket_startup(void)
{
#ifdef _WIN32
    WSADATA data;

    return WSAStartup(MAKEWORD(2, 2), &data);
#else
    return 0;
#endif
}

/* 清理 socket 运行环境。 */
void platform_socket_cleanup(void)
{
#ifdef _WIN32
    WSACleanup();
#endif
}

/* 返回最近一次 socket 错误文本。 */
const char *platform_socket_error(void)
{
    static char buffer[128];

#ifdef _WIN32
    snprintf(buffer, sizeof(buffer), "Winsock error %d", WSAGetLastError());
#else
    snprintf(buffer, sizeof(buffer), "%s", strerror(errno));
#endif
    return buffer;
}

/* 返回当前毫秒时间。 */
uint64_t platform_now_ms(void)
{
#ifdef _WIN32
    return (uint64_t)GetTickCount64();
#else
    struct timeval tv;

    gettimeofday(&tv, NULL);
    return (uint64_t)tv.tv_sec * 1000u + (uint64_t)tv.tv_usec / 1000u;
#endif
}

/* 将 socket 地址格式化到缓冲区。 */
const char *platform_addr_to_string(const struct sockaddr_storage *addr,
                                    char *buffer,
                                    size_t size)
{
    const void *raw_addr = NULL;

    if (addr->ss_family == AF_INET) {
        raw_addr = &((const struct sockaddr_in *)addr)->sin_addr;
    } else if (addr->ss_family == AF_INET6) {
        raw_addr = &((const struct sockaddr_in6 *)addr)->sin6_addr;
    }

    if (raw_addr == NULL || inet_ntop(addr->ss_family, raw_addr, buffer,
                                      (socklen_t)size) == NULL) {
        snprintf(buffer, size, "<unknown>");
    }

    return buffer;
}
