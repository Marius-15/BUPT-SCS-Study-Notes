/*
客户端启动入口
初始化界面风格
打开连接窗口
*/

package chat.client;

import javax.swing.JFrame;
import javax.swing.SwingUtilities;

public class ChatClient {
    public static void main(String[] args) {
        System.setProperty("awt.useSystemAAFontSettings", "on");
        System.setProperty("swing.aatext", "true");
        SwingUtilities.invokeLater(() -> {
            UiStyle.useSystemLookAndFeel();
            JFrame owner = new JFrame();
            owner.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            ConnectionDialog dialog = new ConnectionDialog(owner);
            dialog.setVisible(true);
        });
    }
}
