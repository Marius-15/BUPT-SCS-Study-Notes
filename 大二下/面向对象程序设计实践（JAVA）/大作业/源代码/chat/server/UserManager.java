/*
读取 users.txt
保存用户名密码
提供认证和用户查询功能
*/

package chat.server;

import java.io.BufferedReader;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

public class UserManager {
    private final Map<String, String> users = new LinkedHashMap<>();

    public UserManager(Path userFile) throws IOException {
        load(userFile);
    }

    private void load(Path userFile) throws IOException {
        try (BufferedReader reader = Files.newBufferedReader(userFile, StandardCharsets.UTF_8)) {
            String line;
            int lineNumber = 0;
            while ((line = reader.readLine()) != null) {
                lineNumber++;
                line = line.trim();
                if (line.isEmpty() || line.startsWith("#")) {
                    continue;
                }
                String[] parts = line.split("\\s+", 2);
                if (parts.length != 2) {
                    throw new IOException("用户文件第 " + lineNumber + " 行格式错误，应为：用户名 密码");
                }
                users.put(parts[0], parts[1]);
            }
        }
        if (users.size() < 10) {
            throw new IOException("用户文件中至少需要 10 个用户，当前只有 " + users.size() + " 个。");
        }
    }

    public boolean verify(String username, String password) {
        return password != null && password.equals(users.get(username));
    }

    public boolean exists(String username) {
        return users.containsKey(username);
    }

    public Set<String> allUsers() {
        return Collections.unmodifiableSet(users.keySet());
    }
}
