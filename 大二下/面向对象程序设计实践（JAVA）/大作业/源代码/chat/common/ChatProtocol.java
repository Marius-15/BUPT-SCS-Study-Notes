/*
定义通信协议常量
提供消息拼接和正文提取工具
*/

package chat.common;

public final class ChatProtocol {
    public static final int DEFAULT_PORT = 9000;

    public static final String LOGIN = "LOGIN";
    public static final String CHAT = "CHAT";
    public static final String COMMAND = "COMMAND";
    public static final String AUTH_SUCCESS = "AUTH_SUCCESS";
    public static final String AUTH_FAIL = "AUTH_FAIL";
    public static final String MESSAGE = "MESSAGE";
    public static final String SELF_MESSAGE = "SELF_MESSAGE";
    public static final String SYSTEM = "SYSTEM";
    public static final String HISTORY = "HISTORY";
    public static final String USERLIST = "USERLIST";

    private ChatProtocol() {
    }

    public static String commandLine(String command, String content) {
        if (content == null || content.trim().isEmpty()) {
            return command;
        }
        return command + " " + content;
    }

    public static String bodyOf(String line) {
        int index = line.indexOf(' ');
        if (index < 0 || index + 1 >= line.length()) {
            return "";
        }
        return line.substring(index + 1);
    }
}
