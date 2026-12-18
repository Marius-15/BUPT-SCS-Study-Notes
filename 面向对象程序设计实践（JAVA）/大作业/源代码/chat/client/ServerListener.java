/*
定义服务器消息回调接口
让登录界面和聊天界面都能接收服务器事件
*/

package chat.client;

public interface ServerListener {
    void onAuthSuccess(String message);

    void onAuthFail(String message);

    void onMessage(String message);

    void onSelfMessage(String message);

    void onSystemMessage(String message);

    void onHistory(String message);

    void onUserList(String[] users);

    void onDisconnected(String reason);
}
