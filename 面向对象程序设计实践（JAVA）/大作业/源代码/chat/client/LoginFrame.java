/*
输入服务器 IP 和端口
测试连接
连接成功后进入登录界面
*/

package chat.client;

import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JPasswordField;
import javax.swing.JTextField;
import java.awt.BorderLayout;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.GridLayout;
import java.awt.Insets;

public class LoginFrame extends JFrame implements ServerListener {
    private final ChatConnection connection;
    private final JTextField usernameField = new JTextField();
    private final JPasswordField passwordField = new JPasswordField();
    private final JButton loginButton = new JButton("登  录");

    public LoginFrame(ChatConnection connection) {
        super("聊天室登录");
        this.connection = connection;
        this.connection.setListener(this);
        this.connection.startListening();

        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        getContentPane().setBackground(UiStyle.BACKGROUND);
        setLayout(new BorderLayout(0, 16));

        // 渐变头部
        JPanel headerContent = new JPanel(new GridLayout(2, 1, 0, 3));
        headerContent.setOpaque(false);
        headerContent.add(UiStyle.title("用户登录"));
        headerContent.add(UiStyle.subtitle("使用 users.txt 中的账号进入聊天室"));
        add(UiStyle.gradientHeader(headerContent), BorderLayout.NORTH);

        // 卡片表单
        JPanel card = new JPanel(new BorderLayout(0, 18));
        UiStyle.card(card);

        JPanel fields = new JPanel(new GridBagLayout());
        fields.setOpaque(false);
        UiStyle.textField(usernameField);
        UiStyle.textField(passwordField);
        addField(fields, 0, "用户名", usernameField);
        addField(fields, 1, "密  码", passwordField);

        // 密码可见切换
        JCheckBox showPassword = new JCheckBox("显示密码");
        showPassword.setFont(UiStyle.font(java.awt.Font.PLAIN, 13));
        showPassword.setForeground(UiStyle.MUTED);
        showPassword.setOpaque(false);
        showPassword.addActionListener(e ->
                passwordField.setEchoChar(showPassword.isSelected() ? (char) 0 : '\u2022'));
        GridBagConstraints cb = new GridBagConstraints();
        cb.gridx = 1; cb.gridy = 2;
        cb.anchor = GridBagConstraints.WEST;
        cb.insets = new Insets(2, 0, 6, 0);
        fields.add(showPassword, cb);

        card.add(fields, BorderLayout.CENTER);

        UiStyle.primaryButton(loginButton);
        loginButton.addActionListener(event -> login());
        JPanel buttonPanel = new JPanel(new BorderLayout());
        buttonPanel.setOpaque(false);
        buttonPanel.add(UiStyle.helperText("登录失败后可直接修改账号或密码并重新登录"), BorderLayout.NORTH);
        UiStyle.pad(buttonPanel, 8, 0, 0, 0);
        buttonPanel.add(loginButton, BorderLayout.CENTER);
        card.add(buttonPanel, BorderLayout.SOUTH);
        add(card, BorderLayout.CENTER);

        UiStyle.pad((JPanel) getContentPane(), 18, 28, 28, 28);
        getRootPane().setDefaultButton(loginButton);
        setResizable(false);
        pack();
        setLocationRelativeTo(null);
    }

    private void addField(JPanel fields, int row, String labelText, JTextField field) {
        JLabel label = new JLabel(labelText);
        label.setFont(UiStyle.font(java.awt.Font.PLAIN, 14));
        label.setForeground(UiStyle.TEXT_SECONDARY);

        GridBagConstraints lc = new GridBagConstraints();
        lc.gridx = 0; lc.gridy = row;
        lc.anchor = GridBagConstraints.WEST;
        lc.insets = new Insets(4, 0, 4, 12);
        fields.add(label, lc);

        GridBagConstraints fc = new GridBagConstraints();
        fc.gridx = 1; fc.gridy = row;
        fc.weightx = 1.0;
        fc.fill = GridBagConstraints.HORIZONTAL;
        fc.insets = new Insets(4, 0, 4, 0);
        fields.add(field, fc);
    }

    private void login() {
        String username = usernameField.getText().trim();
        String password = new String(passwordField.getPassword());
        if (username.trim().isEmpty() || password.trim().isEmpty()) {
            JOptionPane.showMessageDialog(this, "用户名和密码不能为空。");
            return;
        }
        loginButton.setEnabled(false);
        loginButton.setText("登录中...");
        connection.login(username, password);
    }

    @Override
    public void onAuthSuccess(String message) {
        ChatRoomFrame chatRoomFrame = new ChatRoomFrame(connection);
        connection.setListener(chatRoomFrame);
        chatRoomFrame.onAuthSuccess(message);
        dispose();
        chatRoomFrame.setVisible(true);
    }

    @Override
    public void onAuthFail(String message) {
        loginButton.setEnabled(true);
        loginButton.setText("登  录");
        JOptionPane.showMessageDialog(this, message, "登录失败", JOptionPane.WARNING_MESSAGE);
    }

    @Override public void onMessage(String message) {}
    @Override public void onSelfMessage(String message) {}
    @Override public void onSystemMessage(String message) {}

    @Override
    public void onDisconnected(String reason) {
        loginButton.setEnabled(true);
        loginButton.setText("登  录");
        JOptionPane.showMessageDialog(this, reason, "连接断开", JOptionPane.WARNING_MESSAGE);
    }

    @Override public void onHistory(String message) {}
    @Override public void onUserList(String[] users) {}
}
