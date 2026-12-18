/*
输入服务器 IP 和端口
测试连接
连接成功后进入登录界面
*/

package chat.client;

import chat.common.ChatProtocol;

import javax.swing.JButton;
import javax.swing.JDialog;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.SwingWorker;
import javax.swing.JTextField;
import java.awt.BorderLayout;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.GridLayout;
import java.awt.Insets;

public class ConnectionDialog extends JDialog {
    private final JTextField hostField = new JTextField("127.0.0.1");
    private final JTextField portField = new JTextField(String.valueOf(ChatProtocol.DEFAULT_PORT));
    private final JButton connectButton = new JButton("连接服务器");

    public ConnectionDialog(JFrame owner) {
        super(owner, "连接服务器", true);
        setDefaultCloseOperation(JDialog.DISPOSE_ON_CLOSE);
        getContentPane().setBackground(UiStyle.BACKGROUND);
        setLayout(new BorderLayout(0, 16));

        // 渐变头部
        JPanel headerContent = new JPanel(new GridLayout(2, 1, 0, 3));
        headerContent.setOpaque(false);
        headerContent.add(UiStyle.title("简易聊天室"));
        headerContent.add(UiStyle.subtitle("请输入服务器地址和端口"));
        add(UiStyle.gradientHeader(headerContent), BorderLayout.NORTH);

        // 卡片表单
        JPanel card = new JPanel(new BorderLayout(0, 16));
        UiStyle.card(card);
        JPanel fields = new JPanel(new GridBagLayout());
        fields.setOpaque(false);
        UiStyle.textField(hostField);
        UiStyle.textField(portField);
        addField(fields, 0, "服务器地址", hostField);
        addField(fields, 1, "端口", portField);
        GridBagConstraints hint = new GridBagConstraints();
        hint.gridx = 1; hint.gridy = 2;
        hint.anchor = GridBagConstraints.WEST;
        hint.insets = new Insets(3, 0, 0, 0);
        fields.add(UiStyle.helperText("服务器默认端口为 9000，端口需大于 8000"), hint);
        card.add(fields, BorderLayout.CENTER);

        UiStyle.primaryButton(connectButton);
        connectButton.addActionListener(event -> connect());
        JPanel buttonPanel = new JPanel(new BorderLayout());
        buttonPanel.setOpaque(false);
        buttonPanel.add(connectButton, BorderLayout.CENTER);
        card.add(buttonPanel, BorderLayout.SOUTH);
        add(card, BorderLayout.CENTER);

        UiStyle.pad((JPanel) getContentPane(), 18, 28, 28, 28);
        getRootPane().setDefaultButton(connectButton);
        setResizable(false);
        pack();
        setLocationRelativeTo(owner);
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

    private void connect() {
        String host = hostField.getText().trim();
        final int port;
        try {
            port = Integer.parseInt(portField.getText().trim());
            if (host.isEmpty()) {
                throw new IllegalArgumentException("服务器地址不能为空。");
            }
            if (port <= 8000 || port > 65535) {
                throw new IllegalArgumentException("端口必须在 8001 到 65535 之间。");
            }
            connectButton.setEnabled(false);
            connectButton.setText("正在连接...");
        } catch (Exception e) {
            JOptionPane.showMessageDialog(this, "连接失败：" + e.getMessage(), "错误", JOptionPane.ERROR_MESSAGE);
            connectButton.setEnabled(true);
            connectButton.setText("连接服务器");
            return;
        }

        new SwingWorker<ChatConnection, Void>() {
            @Override
            protected ChatConnection doInBackground() throws Exception {
                return new ChatConnection(host, port);
            }

            @Override
            protected void done() {
                try {
                    ChatConnection connection = get();
                    dispose();
                    new LoginFrame(connection).setVisible(true);
                } catch (Exception e) {
                    JOptionPane.showMessageDialog(
                            ConnectionDialog.this,
                            "连接失败：" + rootMessage(e),
                            "错误",
                            JOptionPane.ERROR_MESSAGE
                    );
                    connectButton.setEnabled(true);
                    connectButton.setText("连接服务器");
                }
            }
        }.execute();
    }

    private String rootMessage(Exception exception) {
        Throwable cause = exception;
        while (cause.getCause() != null) {
            cause = cause.getCause();
        }
        return cause.getMessage() == null ? cause.getClass().getSimpleName() : cause.getMessage();
    }
}
