# DNS Relay 课程设计

这是一个 C 语言实现的 DNS 中继服务器，满足课程设计要求：

- 读取 `域名-IP地址` 静态对照表。
- 表中命中普通 IPv4 地址时，直接向客户端返回 A 记录。
- 表中命中 `0.0.0.0` 时，返回 NXDOMAIN，用于拦截不良网站。
- 表中未命中时，将查询转发到上游 DNS 服务器，并把响应转回客户端。
- 对转发请求进行 DNS ID 转换，支持多个客户端并发查询。
- 使用 `select` 处理 UDP 收发和超时清理，避免忙等待。

## 构建

Windows/MSYS2 MinGW：

```powershell
mingw32-make
```

或者直接：

```powershell
gcc -std=c11 -Wall -Wextra -O2 -Isrc src/*.c -o dnsrelay.exe -lws2_32
```

Linux：

```bash
make
```

## 运行

兼容参考实现的参数形式：

```powershell
.\dnsrelay.exe [-d|-dd] [-p port] [dns-server-ipaddr] [filename]
```

示例：

```powershell
.\dnsrelay.exe -dd 10.3.9.5 dnsrelay.txt
```

默认监听 53 端口。Windows 下监听 53 端口通常需要管理员权限。为普通用户测试，可以使用 `-p 53053`。上游 DNS 建议先通过 `ipconfig /all` 查看本机真实配置：

```powershell
.\dnsrelay.exe -dd -p 53053 10.3.9.5 dnsrelay.txt
```

## 测试命令

本地表命中：

```powershell
nslookup -port=53053 bupt 127.0.0.1
```

拦截：

```powershell
nslookup -port=53053 test0.cn 127.0.0.1
```

中继：

```powershell
nslookup -port=53053 www.bupt.edu.cn 127.0.0.1
```
