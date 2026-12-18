/*
封装客户端 Socket 通信
发送登录、聊天、命令
后台监听服务器消息
按协议分发回调
*/

package chat.client;

import chat.common.ChatProtocol;

import javax.swing.SwingUtilities;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.function.Consumer;

public class ChatConnection {
    private final Socket socket;
    private final BufferedReader reader;
    private final PrintWriter writer;

    private volatile ServerListener listener;
    private volatile boolean running = true;

    public ChatConnection(String host, int port) throws IOException {
        this.socket = new Socket(host, port);
        this.reader = new BufferedReader(new InputStreamReader(socket.getInputStream(), StandardCharsets.UTF_8));
        this.writer = new PrintWriter(new OutputStreamWriter(socket.getOutputStream(), StandardCharsets.UTF_8), true);
    }

    public void setListener(ServerListener listener) {
        this.listener = listener;
    }

    public void startListening() {
        Thread thread = new Thread(this::readLoop, "client-reader");
        thread.setDaemon(true);
        thread.start();
    }

    public void login(String username, String password) {
        writer.println(ChatProtocol.LOGIN + " " + username + " " + password);
    }

    public void sendChat(String content) {
        writer.println(ChatProtocol.CHAT + " " + content);
    }

    public void sendCommand(String command) {
        writer.println(ChatProtocol.COMMAND + " " + command);
    }

    public void close() {
        running = false;
        try {
            socket.close();
        } catch (IOException ignored) {
        }
    }

    private void readLoop() {
        try {
            String line;
            while (running && (line = reader.readLine()) != null) {
                dispatch(line);
            }
            notifyDisconnected("与服务器的连接已断开。");
        } catch (IOException e) {
            if (running) {
                notifyDisconnected("连接异常：" + e.getMessage());
            }
        }
    }

    private void dispatch(String line) {
        String body = ChatProtocol.bodyOf(line);
        if (line.startsWith(ChatProtocol.AUTH_SUCCESS)) {
            dispatchToCurrent(current -> current.onAuthSuccess(body));
        } else if (line.startsWith(ChatProtocol.AUTH_FAIL)) {
            dispatchToCurrent(current -> current.onAuthFail(body));
        } else if (line.startsWith(ChatProtocol.MESSAGE)) {
            dispatchToCurrent(current -> current.onMessage(body));
        } else if (line.startsWith(ChatProtocol.SELF_MESSAGE)) {
            dispatchToCurrent(current -> current.onSelfMessage(body));
        } else if (line.startsWith(ChatProtocol.SYSTEM)) {
            dispatchToCurrent(current -> current.onSystemMessage(body));
        } else if (line.startsWith(ChatProtocol.HISTORY)) {
            dispatchToCurrent(current -> current.onHistory(body));
        } else if (line.startsWith(ChatProtocol.USERLIST)) {
            String[] users = body.isEmpty() ? new String[0] : body.split(",");
            dispatchToCurrent(current -> current.onUserList(users));
        }
    }

    private void notifyDisconnected(String reason) {
        dispatchToCurrent(current -> current.onDisconnected(reason));
    }

    private void dispatchToCurrent(Consumer<ServerListener> event) {
        SwingUtilities.invokeLater(() -> {
            ServerListener current = listener;
            if (current != null) {
                event.accept(current);
            }
        });
    }
}
