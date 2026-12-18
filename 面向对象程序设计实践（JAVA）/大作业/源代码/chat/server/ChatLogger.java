/*
记录登录成功、失败、退出和服务器日志
管理 logs 目录和日志文件
*/

package chat.server;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Collections;

public class ChatLogger {
    private static final DateTimeFormatter FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    private final Path logDirectory;
    private final Path serverLogFile;

    public ChatLogger(Path logDirectory) throws IOException {
        this.logDirectory = logDirectory;
        Files.createDirectories(logDirectory);
        this.serverLogFile = logDirectory.resolve("server.log");
    }

    public synchronized void loginSuccess(String username, String ip) {
        write(username, "登录成功，IP=" + ip);
    }

    public synchronized void loginFailure(String username, String ip) {
        String safeUser = username == null || username.trim().isEmpty() ? "unknown" : username;
        write(safeUser, "登录失败，IP=" + ip);
    }

    public synchronized void logout(String username, String ip) {
        write(username, "退出聊天室，IP=" + ip);
    }

    public synchronized void server(String message) {
        writeLine(serverLogFile, timePrefix() + "[SERVER] " + message);
    }

    private void write(String username, String message) {
        String line = timePrefix() + "[" + username + "] " + message;
        writeLine(serverLogFile, line);
        writeLine(logDirectory.resolve(username + ".log"), line);
    }

    private void writeLine(Path file, String line) {
        try {
            Files.write(
                    file,
                    Collections.singletonList(line),
                    StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE,
                    StandardOpenOption.APPEND
            );
        } catch (IOException e) {
            System.err.println("写日志失败：" + e.getMessage());
        }
    }

    private String timePrefix() {
        return "[" + LocalDateTime.now().format(FORMATTER) + "]";
    }
}
