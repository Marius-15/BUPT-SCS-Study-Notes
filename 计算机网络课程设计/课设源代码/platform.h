#ifndef DNSRELAY_PLATFORM_H
#define DNSRELAY_PLATFORM_H

/* 跨平台 socket 辅助接口。 */

#ifdef _WIN32
#ifndef _WIN32_WINNT
#define _WIN32_WINNT 0x0600
#endif
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>

/* Windows 下的 socket 类型别名。 */
typedef SOCKET socket_t;
#define socket_close closesocket
#define SOCKET_INVALID INVALID_SOCKET
#else
#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

/* Unix 类系统下的 socket 类型别名。 */
typedef int socket_t;
#define socket_close close
#define SOCKET_INVALID (-1)
#endif

#include <stddef.h>
#include <stdint.h>

/* 初始化 socket 运行环境。 */
int platform_socket_startup(void);

/* 清理 socket 运行环境。 */
void platform_socket_cleanup(void);

/* 返回最近一次 socket 错误文本。 */
const char *platform_socket_error(void);

/* 返回当前毫秒时间。 */
uint64_t platform_now_ms(void);

/* 将 socket 地址格式化到缓冲区。 */
const char *platform_addr_to_string(const struct sockaddr_storage *addr,
                                    char *buffer,
                                    size_t size);

#endif
