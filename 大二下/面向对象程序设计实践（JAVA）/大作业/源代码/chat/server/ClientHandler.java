/*
每个客户端连接对应一个处理对象
负责登录认证
接收客户端消息
区分群聊、私聊、命令
控制匿名状态
用户退出时清理资源
*/

package chat.server;

import chat.common.ChatProtocol;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;

public class ClientHandler implements Runnable {
    private static final DateTimeFormatter TIME_FMT = DateTimeFormatter.ofPattern("HH:mm:ss");

    private final ChatServer server;
    private final Socket socket;
    private final BufferedReader reader;
    private final PrintWriter writer;
    private final String ipAddress;

    private String username;
    private boolean authenticated;
    private boolean anonymous;

    public ClientHandler(ChatServer server, Socket socket) throws IOException {
        this.server = server;
        this.socket = socket;
        this.reader = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8));
        this.writer = new PrintWriter(new OutputStreamWriter(socket.getOutputStream(), StandardCharsets.UTF_8), true);
        this.ipAddress = socket.getInetAddress().getHostAddress();
    }

    @Override
    public void run() {
        try {
            authenticate();
            if (authenticated) {
                readChatLoop();
            }
        } catch (IOException e) {
            if (authenticated) {
                sendSystem("连接异常：" + e.getMessage());
            }
        } finally {
            close();
        }
    }

    private void authenticate() throws IOException {
        String line;
        while ((line = reader.readLine()) != null) {
            if (!line.startsWith(ChatProtocol.LOGIN + " ")) {
                sendAuthFail("请先登录。");
                continue;
            }
            String[] parts = ChatProtocol.bodyOf(line).split("\\s+", 2);
            if (parts.length != 2) {
                String attemptedUsername = parts.length == 0 ? null : parts[0];
                server.getLogger().loginFailure(attemptedUsername, ipAddress);
                sendAuthFail("用户名或密码不能为空。");
                continue;
            }
            String loginName = parts[0];
            String password = parts[1];
            if (!server.getUserManager().verify(loginName, password)) {
                server.getLogger().loginFailure(loginName, ipAddress);
                sendAuthFail("用户名或密码错误，请重新输入。");
                continue;
            }
            if (!server.register(loginName, this)) {
                server.getLogger().loginFailure(loginName, ipAddress);
                sendAuthFail("该用户已经在线，请换一个账号登录。");
                continue;
            }
            username = loginName;
            authenticated = true;
            server.getLogger().loginSuccess(username, ipAddress);
            send(ChatProtocol.AUTH_SUCCESS, "登录成功，欢迎 " + username + "！");
            server.getHistory().forEach(msg -> send(ChatProtocol.HISTORY, msg));
            server.broadcastSystem(username + " 进入聊天室。");
            server.broadcastUserList();
            break;
        }
    }

    private void readChatLoop() throws IOException {
        String line;
        while ((line = reader.readLine()) != null) {
            if (line.startsWith(ChatProtocol.CHAT + " ")) {
                handleChat(ChatProtocol.bodyOf(line).trim());
            } else if (line.startsWith(ChatProtocol.COMMAND + " ")) {
                handleCommand(ChatProtocol.bodyOf(line).trim().toLowerCase());
            } else {
                sendSystem("无法识别的消息格式。");
            }
        }
    }

    private void handleChat(String content) {
        if (content.trim().isEmpty()) {
            return;
        }
        if (content.startsWith("@@")) {
            handleCommand(content.substring(2).trim().toLowerCase());
            return;
        }
        if (content.startsWith("@") && content.length() > 1) {
            int split = content.indexOf(' ');
            if (split <= 1) {
                sendSystem("私聊格式：@用户名 消息内容");
                return;
            }
            String target = content.substring(1, split).trim();
            String message = content.substring(split + 1).trim();
            if (target.isEmpty() || message.isEmpty()) {
                sendSystem("私聊格式：@用户名 消息内容");
                return;
            }
            server.privateMessage(this, target, message);
            return;
        }
        server.broadcastMessage(this, content);
    }

    private void handleCommand(String command) {
        switch (command) {
            case "list":
                sendSystem("当前在线用户：" + String.join("、", server.onlineUsers()));
                break;
            case "quit":
                sendSystem("正在退出聊天室。");
                close();
                break;
            case "showanonymous":
                sendSystem("当前聊天方式：" + (anonymous ? "匿名" : "实名"));
                break;
            case "anonymous":
                anonymous = !anonymous;
                sendSystem("已切换为" + (anonymous ? "匿名" : "实名") + "聊天。");
                break;
            default:
                sendSystem("未知命令：" + command);
        }
    }

    public String displayName() {
        return anonymous ? "匿名用户" : username;
    }

    public String username() {
        return username;
    }

    public String ipAddress() {
        return ipAddress;
    }

    public void sendMessage(String text) {
        send(ChatProtocol.MESSAGE, text);
    }

    public void sendSelfMessage(String text) {
        send(ChatProtocol.SELF_MESSAGE, text);
    }

    public void sendSystem(String text) {
        send(ChatProtocol.SYSTEM, withTimestamp(text));
    }

    private void sendAuthFail(String text) {
        send(ChatProtocol.AUTH_FAIL, text);
    }

    private void send(String type, String text) {
        writer.println(ChatProtocol.commandLine(type, text));
    }

    private String withTimestamp(String text) {
        if (text != null && text.matches("^\\[\\d{2}:\\d{2}:\\d{2}\\].*")) {
            return text;
        }
        return "[" + LocalTime.now().format(TIME_FMT) + "] " + text;
    }

    public void sendUserList(String list) {
        send(ChatProtocol.USERLIST, list);
    }

    public void close() {
        boolean wasAuthenticated = authenticated;
        authenticated = false;
        if (username != null) {
            server.unregister(username, this);
        }
        try {
            socket.close();
        } catch (IOException ignored) {
        }
        if (wasAuthenticated && username != null) {
            server.getLogger().logout(username, ipAddress);
            server.broadcastSystem(username + " 离开聊天室。");
            server.broadcastUserList();
        }
    }
}
