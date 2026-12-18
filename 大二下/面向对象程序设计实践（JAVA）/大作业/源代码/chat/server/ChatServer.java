/* 
服务端主入口
监听端口
接收客户端连接
管理在线用户
群发、系统广播、历史记录、在线列表同步
处理服务器控制台命令
*/

package chat.server;

import chat.common.ChatProtocol;

import java.io.IOException;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.Scanner;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedDeque;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class ChatServer {
    private static final DateTimeFormatter TIME_FMT = DateTimeFormatter.ofPattern("HH:mm:ss");
    private static final int MAX_HISTORY = 50;

    private final UserManager userManager;
    private final ChatLogger logger;
    private final int port;
    private final Map<String, ClientHandler> onlineClients = new ConcurrentHashMap<>();
    private final ExecutorService clientPool = Executors.newCachedThreadPool();
    private final Deque<String> messageHistory = new ConcurrentLinkedDeque<>();

    private volatile boolean running = true;
    private ServerSocket serverSocket;

    public ChatServer(Path userFile, int port) throws IOException {
        if (port <= 8000 || port > 65535) {
            throw new IllegalArgumentException("服务器端口必须在 8001 到 65535 之间。");
        }
        this.userManager = new UserManager(userFile);
        this.logger = new ChatLogger(Paths.get("logs"));
        this.port = port;
    }

    public static void main(String[] args) {
        Path userFile = args.length >= 1 ? Paths.get(args[0]) : Paths.get("users.txt");
        int port = args.length >= 2 ? Integer.parseInt(args[1]) : ChatProtocol.DEFAULT_PORT;
        try {
            ChatServer server = new ChatServer(userFile, port);
            server.start();
        } catch (Exception e) {
            System.err.println("服务器启动失败：" + e.getMessage());
        }
    }

    public void start() throws IOException {
        serverSocket = new ServerSocket(port);
        logger.server("服务器启动，端口=" + port + "，用户数=" + userManager.allUsers().size());
        System.out.println("服务器已启动，端口：" + port);
        System.out.println("命令：list / listall / quit");
        Thread consoleThread = new Thread(this::runConsole, "server-console");
        consoleThread.setDaemon(true);
        consoleThread.start();

        while (running) {
            try {
                Socket socket = serverSocket.accept();
                clientPool.execute(new ClientHandler(this, socket));
            } catch (IOException e) {
                if (running) {
                    System.err.println("接受客户端连接失败：" + e.getMessage());
                }
            }
        }
        clientPool.shutdownNow();
        logger.server("服务器关闭");
    }

    private void runConsole() {
        Scanner scanner = new Scanner(System.in);
        while (running) {
            System.out.print("server> ");
            if (!scanner.hasNextLine()) {
                break;
            }
            String command = scanner.nextLine().trim().toLowerCase();
            switch (command) {
                case "list":
                    System.out.println("在线用户：" + String.join("、", onlineUsers()));
                    break;
                case "listall":
                    System.out.println("全部用户：" + String.join("、", userManager.allUsers()));
                    break;
                case "quit":
                    shutdown();
                    break;
                case "":
                    break;
                default:
                    System.out.println("未知命令：" + command);
            }
        }
    }

    public boolean register(String username, ClientHandler handler) {
        return onlineClients.putIfAbsent(username, handler) == null;
    }

    public void unregister(String username, ClientHandler handler) {
        onlineClients.remove(username, handler);
    }

    public List<String> onlineUsers() {
        List<String> names = new ArrayList<>(onlineClients.keySet());
        Collections.sort(names);
        return names;
    }

    public void broadcastMessage(ClientHandler sender, String content) {
        String timestamp = LocalTime.now().format(TIME_FMT);
        String text = "[" + timestamp + "] " + sender.displayName() + "：" + content;
        addHistory(text);
        onlineClients.values().forEach(client -> {
            if (client == sender) {
                client.sendSelfMessage(text);
            } else {
                client.sendMessage(text);
            }
        });
    }

    public void privateMessage(ClientHandler sender, String targetName, String content) {
        ClientHandler target = onlineClients.get(targetName);
        if (target == null) {
            sender.sendSystem("用户 " + targetName + " 不在线，私聊发送失败。");
            return;
        }
        String timestamp = LocalTime.now().format(TIME_FMT);
        String senderName = sender.displayName();
        String toTarget = "[" + timestamp + "] [私聊] " + senderName + " 对你说：" + content;
        String toSender = "[" + timestamp + "] [私聊] 你对 " + targetName + " 说：" + content;
        target.sendMessage(toTarget);
        sender.sendSelfMessage(toSender);
    }

    public void broadcastSystem(String content) {
        String timestamp = LocalTime.now().format(TIME_FMT);
        String text = "[" + timestamp + "] " + content;
        addHistory(text);
        onlineClients.values().forEach(client -> client.sendSystem(text));
    }

    private void addHistory(String message) {
        messageHistory.addLast(message);
        while (messageHistory.size() > MAX_HISTORY) {
            messageHistory.pollFirst();
        }
    }

    public List<String> getHistory() {
        return new ArrayList<>(messageHistory);
    }

    public void broadcastUserList() {
        String list = String.join(",", onlineUsers());
        onlineClients.values().forEach(client -> client.sendUserList(list));
    }

    public UserManager getUserManager() {
        return userManager;
    }

    public ChatLogger getLogger() {
        return logger;
    }

    public void shutdown() {
        running = false;
        broadcastSystem("服务器即将关闭。");
        onlineClients.values().forEach(ClientHandler::close);
        try {
            if (serverSocket != null) {
                serverSocket.close();
            }
        } catch (IOException ignored) {
        }
    }
}
