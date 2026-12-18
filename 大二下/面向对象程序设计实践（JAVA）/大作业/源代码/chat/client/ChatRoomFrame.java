/*
聊天主窗口
显示消息
展示在线用户
输入并发送消息
搜索消息
未读提醒
快捷命令按钮
声音开关
*/

package chat.client;

import javax.swing.BorderFactory;
import javax.swing.DefaultListModel;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JPopupMenu;
import javax.swing.JScrollPane;
import javax.swing.JSplitPane;
import javax.swing.JTextField;
import javax.swing.ListSelectionModel;
import javax.swing.SwingConstants;
import javax.swing.SwingUtilities;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Component;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.GridLayout;
import java.awt.RenderingHints;
import java.awt.Taskbar;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;

public class ChatRoomFrame extends JFrame implements ServerListener {
    private static final DateTimeFormatter TIME_FMT = DateTimeFormatter.ofPattern("HH:mm:ss");

    private final ChatConnection connection;
    private final JTextField inputField = new JTextField();
    private final JLabel statusLabel = new JLabel("已连接");
    private final JTextField searchField = new JTextField();
    private final JPanel messagePanel = new JPanel();
    private final JScrollPane messageScrollPane;
    private final DefaultListModel<String> userListModel = new DefaultListModel<>();
    private final JList<String> userList = new JList<>(userListModel);
    private final JButton soundToggleBtn = new JButton("声音：开");
    private final JLabel unreadLabel = new JLabel();
    private final JPopupMenu emojiMenu;

    private String username = "";
    private int unreadCount;
    private final List<JPanel> messageWrappers = new ArrayList<>();

    public ChatRoomFrame(ChatConnection connection) {
        super("ChatX - 简易聊天室");
        this.connection = connection;
        this.emojiMenu = EmojiPicker.create(inputField);

        setDefaultCloseOperation(JFrame.DO_NOTHING_ON_CLOSE);
        getContentPane().setBackground(UiStyle.BACKGROUND);
        setLayout(new BorderLayout());

        // ===== 渐变头部区域 =====
        JPanel headerContent = new JPanel(new BorderLayout(8, 0));
        headerContent.setOpaque(false);
        JPanel titleWrap = new JPanel(new GridLayout(2, 1, 0, 2));
        titleWrap.setOpaque(false);
        titleWrap.add(UiStyle.title("ChatX 聊天室"));
        titleWrap.add(UiStyle.subtitle("群聊 / 私聊 / 匿名聊天 / 消息搜索"));
        headerContent.add(titleWrap, BorderLayout.WEST);

        JPanel statusWrap = new JPanel(new FlowLayout(FlowLayout.RIGHT, 8, 0));
        statusWrap.setOpaque(false);
        unreadLabel.setFont(UiStyle.font(Font.BOLD, 13));
        unreadLabel.setForeground(UiStyle.ON_PRIMARY);
        unreadLabel.setOpaque(true);
        unreadLabel.setBackground(UiStyle.UNREAD);
        unreadLabel.setBorder(BorderFactory.createEmptyBorder(5, 10, 5, 10));
        unreadLabel.setVisible(false);
        statusWrap.add(unreadLabel);
        statusLabel.setFont(UiStyle.font(Font.PLAIN, 13));
        statusLabel.setForeground(UiStyle.ON_PRIMARY);
        statusLabel.setOpaque(true);
        statusLabel.setBackground(UiStyle.HEADER_BADGE);
        statusLabel.setBorder(BorderFactory.createEmptyBorder(5, 10, 5, 10));
        statusWrap.add(statusLabel);
        headerContent.add(statusWrap, BorderLayout.EAST);

        add(UiStyle.gradientHeader(headerContent), BorderLayout.NORTH);

        // ===== 消息区域 =====
        messagePanel.setLayout(new BoxLayoutY(messagePanel));
        messagePanel.setOpaque(false);
        messagePanel.setBorder(BorderFactory.createEmptyBorder(8, 0, 8, 0));

        JPanel messageContainer = new JPanel(new BorderLayout());
        messageContainer.setOpaque(false);
        messageContainer.add(messagePanel, BorderLayout.NORTH);

        messageScrollPane = new JScrollPane(messageContainer);
        messageScrollPane.setBorder(BorderFactory.createEmptyBorder());
        messageScrollPane.setOpaque(false);
        messageScrollPane.getViewport().setOpaque(false);
        messageScrollPane.getVerticalScrollBar().setUnitIncrement(16);

        // ===== 用户列表面板 =====
        JPanel userListPanel = createUserListPanel();

        JSplitPane splitPane = new JSplitPane(JSplitPane.HORIZONTAL_SPLIT, messageScrollPane, userListPanel);
        splitPane.setResizeWeight(0.78);
        splitPane.setDividerSize(1);
        splitPane.setBorder(null);
        splitPane.setOpaque(false);
        splitPane.setDividerLocation(680);

        // ===== 搜索栏 =====
        JPanel searchBar = new JPanel(new BorderLayout(8, 0));
        searchBar.setOpaque(false);
        searchField.setFont(UiStyle.font(Font.PLAIN, 14));
        searchField.setForeground(UiStyle.TEXT);
        searchField.setBackground(UiStyle.CARD);
        searchField.setPreferredSize(new Dimension(200, 32));
        searchField.setToolTipText("输入关键字筛选当前窗口中的消息");
        searchField.setBorder(BorderFactory.createCompoundBorder(
                UiStyle.roundedBorder(), BorderFactory.createEmptyBorder(5, 10, 5, 10)));
        searchField.getDocument().addDocumentListener(new SimpleDocListener(this::filterMessages));

        JLabel searchLabel = new JLabel("搜索消息");
        searchLabel.setFont(UiStyle.font(Font.BOLD, 13));
        searchLabel.setForeground(UiStyle.TEXT_SECONDARY);
        searchBar.add(searchLabel, BorderLayout.WEST);
        searchBar.add(searchField, BorderLayout.CENTER);

        JPanel toolBtns = new JPanel(new FlowLayout(FlowLayout.RIGHT, 6, 0));
        toolBtns.setOpaque(false);

        // 声音按钮
        UiStyle.secondaryButton(soundToggleBtn);
        soundToggleBtn.setToolTipText("切换通知音");
        soundToggleBtn.addActionListener(e -> {
            SoundUtil.setEnabled(!SoundUtil.isEnabled());
            soundToggleBtn.setText(SoundUtil.isEnabled() ? "声音：开" : "声音：关");
        });
        toolBtns.add(soundToggleBtn);

        searchBar.add(toolBtns, BorderLayout.EAST);

        // ===== 命令按钮栏 =====
        JPanel commandBar = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 0));
        commandBar.setOpaque(false);
        commandBar.add(UiStyle.sectionTitle("快捷命令"));
        addCommandButton(commandBar, "@@list 在线列表", "list");
        addCommandButton(commandBar, "@@anonymous 切换匿名", "anonymous");
        addCommandButton(commandBar, "@@showanonymous 匿名状态", "showanonymous");
        addCommandButton(commandBar, "@@quit 退出", "quit");

        // ===== 输入区域 =====
        JPanel inputPanel = new JPanel(new BorderLayout(8, 0));
        inputPanel.setOpaque(false);
        UiStyle.textField(inputField);
        inputField.setFont(UiStyle.messageFont(Font.PLAIN, 15));
        inputField.setPreferredSize(new Dimension(0, 40));
        inputField.setToolTipText("普通文字为群聊；@用户名 内容 为私聊；@@命令 为系统命令");
        inputPanel.add(inputField, BorderLayout.CENTER);

        JButton sendBtn = new JButton("发 送");
        UiStyle.primaryButton(sendBtn);
        sendBtn.addActionListener(e -> send());

        JButton emojiButton = new JButton("表情");
        UiStyle.secondaryButton(emojiButton);
        emojiButton.setToolTipText("插入表情");
        emojiButton.addActionListener(e -> emojiMenu.show(emojiButton, 0, emojiButton.getHeight()));

        JPanel inputActions = new JPanel(new FlowLayout(FlowLayout.RIGHT, 8, 0));
        inputActions.setOpaque(false);
        inputActions.add(emojiButton);
        inputActions.add(sendBtn);
        inputPanel.add(inputActions, BorderLayout.EAST);

        // ===== 底部整体面板 =====
        JPanel bottomArea = new JPanel(new BorderLayout(0, 10));
        bottomArea.setOpaque(false);
        bottomArea.setBorder(BorderFactory.createEmptyBorder(10, 16, 14, 16));
        bottomArea.add(commandBar, BorderLayout.NORTH);
        JPanel composer = new JPanel(new BorderLayout(0, 6));
        composer.setOpaque(false);
        JPanel helpPanel = new JPanel(new GridLayout(2, 1, 0, 2));
        helpPanel.setOpaque(false);
        helpPanel.add(UiStyle.helperText("聊天格式：普通文字 = 群聊    @用户名 内容 = 私聊"));
        helpPanel.add(UiStyle.helperText("系统命令：@@list    @@anonymous    @@showanonymous    @@quit"));
        composer.add(helpPanel, BorderLayout.NORTH);
        composer.add(inputPanel, BorderLayout.CENTER);
        bottomArea.add(composer, BorderLayout.SOUTH);

        // ===== 中央区域组装 =====
        JPanel centerArea = new JPanel(new BorderLayout(0, 6));
        centerArea.setOpaque(false);
        centerArea.add(searchBar, BorderLayout.NORTH);
        centerArea.add(splitPane, BorderLayout.CENTER);

        // ===== 组装 =====
        JPanel body = new JPanel(new BorderLayout(0, 6));
        body.setOpaque(false);
        body.setBorder(BorderFactory.createEmptyBorder(12, 16, 0, 16));
        body.add(centerArea, BorderLayout.CENTER);
        body.add(bottomArea, BorderLayout.SOUTH);

        add(body, BorderLayout.CENTER);

        // ===== 事件绑定 =====
        inputField.addActionListener(event -> send());
        addWindowListener(new WindowAdapter() {
            @Override
            public void windowClosing(WindowEvent e) {
                connection.sendCommand("quit");
                connection.close();
                dispose();
            }

            @Override
            public void windowActivated(WindowEvent e) {
                clearUnread();
            }
        });

        appendSystem("欢迎使用聊天室。普通文字为群聊；@用户名 内容 为私聊；@@ 开头为系统命令。");
        setSize(960, 640);
        setMinimumSize(new Dimension(760, 520));
        setLocationRelativeTo(null);
        inputField.requestFocusInWindow();
    }

    // ==================== 用户列表面板 ====================

    private JPanel createUserListPanel() {
        JPanel panel = new JPanel(new BorderLayout()) {
            @Override
            protected void paintComponent(Graphics g) {
                Graphics2D g2 = (Graphics2D) g.create();
                g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
                g2.setColor(UiStyle.USER_LIST_BG);
                g2.fillRoundRect(0, 0, getWidth(), getHeight(), 10, 10);
                g2.dispose();
            }
        };
        panel.setOpaque(false);
        panel.setBorder(BorderFactory.createEmptyBorder(12, 12, 12, 12));

        JLabel title = new JLabel("在线成员", SwingConstants.CENTER);
        title.setFont(UiStyle.font(Font.BOLD, 14));
        title.setForeground(UiStyle.TEXT_SECONDARY);
        title.setBorder(BorderFactory.createEmptyBorder(0, 0, 10, 0));
        panel.add(title, BorderLayout.NORTH);

        JLabel hint = UiStyle.helperText("点击成员可快速发起私聊");
        hint.setHorizontalAlignment(SwingConstants.CENTER);
        hint.setBorder(BorderFactory.createEmptyBorder(8, 0, 0, 0));
        panel.add(hint, BorderLayout.SOUTH);

        userListModel.addListDataListener(new SimpleListDataListener(() ->
                title.setText("在线成员 (" + userListModel.size() + ")")));

        userList.setFont(UiStyle.font(Font.PLAIN, 14));
        userList.setForeground(UiStyle.TEXT);
        userList.setBackground(UiStyle.USER_LIST_BG);
        userList.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        userList.setFixedCellHeight(34);
        userList.setCellRenderer(new UserListCellRenderer());
        userList.addListSelectionListener(e -> {
            if (!e.getValueIsAdjusting()) {
                String selected = userList.getSelectedValue();
                if (selected != null && !selected.equals(username)) {
                    String current = inputField.getText();
                    if (!current.startsWith("@" + selected)) {
                        inputField.setText("@" + selected + " " + current);
                    }
                    inputField.requestFocus();
                }
            }
        });

        JScrollPane listScroll = new JScrollPane(userList);
        listScroll.setBorder(null);
        listScroll.setOpaque(false);
        listScroll.getViewport().setOpaque(false);
        panel.add(listScroll, BorderLayout.CENTER);
        panel.setPreferredSize(new Dimension(175, 0));
        return panel;
    }

    // ==================== 命令按钮 ====================

    private void addCommandButton(JPanel panel, String title, String command) {
        JButton btn = new JButton(title);
        if ("quit".equals(command)) {
            UiStyle.dangerButton(btn);
        } else {
            UiStyle.secondaryButton(btn);
        }
        btn.setToolTipText(commandHelp(command));
        btn.addActionListener(e -> connection.sendCommand(command));
        panel.add(btn);
    }

    private String commandHelp(String command) {
        switch (command) {
            case "list":
                return "列出当前在线用户";
            case "anonymous":
                return "切换匿名或实名聊天";
            case "showanonymous":
                return "显示当前聊天方式";
            case "quit":
                return "退出聊天室";
            default:
                return command;
        }
    }

    private void send() {
        String content = inputField.getText().trim();
        if (content.isEmpty()) return;
        if (content.startsWith("@@"))
            connection.sendCommand(content.substring(2).trim());
        else
            connection.sendChat(content);
        inputField.setText("");
    }

    // ==================== 消息管理 ====================

    private void addBubble(String text, Color bg, ChatBubble.Side side) {
        ChatBubble bubble = new ChatBubble(text, bg, side);
        JPanel wrapper = new JPanel(new BorderLayout());
        wrapper.setOpaque(false);
        wrapper.add(bubble, BorderLayout.CENTER);
        wrapper.setBorder(BorderFactory.createEmptyBorder(3, 14, 3, 14));
        wrapper.putClientProperty("messageText", text);

        addMessageWrapper(wrapper);
    }

    private void addPresenceNotice(String text, boolean entering) {
        JLabel label = new JLabel(text, SwingConstants.CENTER);
        label.setFont(UiStyle.font(Font.BOLD, 13));
        label.setForeground(entering ? UiStyle.JOIN_TEXT : UiStyle.TEXT_SECONDARY);
        label.setBorder(BorderFactory.createEmptyBorder(6, 14, 6, 14));

        JPanel notice = new JPanel(new FlowLayout(FlowLayout.CENTER, 0, 0)) {
            @Override
            protected void paintComponent(Graphics g) {
                Graphics2D g2 = (Graphics2D) g.create();
                g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
                g2.setColor(entering ? UiStyle.JOIN_NOTICE : UiStyle.LEAVE_NOTICE);
                g2.fillRoundRect(0, 0, getWidth(), getHeight(), 16, 16);
                g2.dispose();
            }
        };
        notice.setOpaque(false);
        notice.add(label);

        JPanel wrapper = new JPanel(new FlowLayout(FlowLayout.CENTER, 0, 0));
        wrapper.setOpaque(false);
        wrapper.setBorder(BorderFactory.createEmptyBorder(5, 14, 5, 14));
        wrapper.add(notice);
        wrapper.putClientProperty("messageText", text);

        addMessageWrapper(wrapper);
    }

    private void addMessageWrapper(JPanel wrapper) {
        messageWrappers.add(wrapper);
        messagePanel.add(wrapper);
        messagePanel.revalidate();
        messagePanel.repaint();

        SwingUtilities.invokeLater(() ->
                messageScrollPane.getVerticalScrollBar().setValue(
                        messageScrollPane.getVerticalScrollBar().getMaximum()));
    }

    private void filterMessages() {
        String keyword = searchField.getText().trim().toLowerCase();
        for (JPanel w : messageWrappers) {
            if (keyword.isEmpty()) {
                w.setVisible(true);
                continue;
            }
            Object messageText = w.getClientProperty("messageText");
            w.setVisible(messageText != null && messageText.toString().toLowerCase().contains(keyword));
        }
        messagePanel.revalidate();
        messagePanel.repaint();
    }

    // ==================== 消息类型判断 ====================

    private String extractUsername(String authMsg) {
        String prefix = "\u767B\u5F55\u6210\u529F\uFF0C\u6B22\u8FCE ";
        String suffix = "\uFF01";
        int s = authMsg.indexOf(prefix), e = authMsg.indexOf(suffix);
        return (s >= 0 && e > s) ? authMsg.substring(s + prefix.length(), e) : "";
    }

    private boolean isSelfMessage(String text) {
        if (username.isEmpty()) return false;
        if (text.contains("[私聊] 你对 ")) return true;
        String afterTS = stripTimestamp(text);
        int ci = afterTS.indexOf("\uFF1A");
        return ci > 0 && afterTS.substring(0, ci).equals(username);
    }

    private static String stripTimestamp(String text) {
        return (text.startsWith("[") && text.length() > 10 && text.charAt(9) == ']')
                ? text.substring(10).trim() : text;
    }

    private boolean isPresenceMessage(String message) {
        return message.endsWith(" 进入聊天室。") || message.endsWith(" 离开聊天室。");
    }

    private void registerUnreadMessage() {
        if (isActive() && (getExtendedState() & JFrame.ICONIFIED) == 0) {
            return;
        }
        unreadCount++;
        unreadLabel.setText("未读 " + unreadCount);
        unreadLabel.setVisible(true);
        updateWindowTitle();
        requestTaskbarAttention();
    }

    private void clearUnread() {
        if (unreadCount == 0) {
            return;
        }
        unreadCount = 0;
        unreadLabel.setVisible(false);
        updateWindowTitle();
    }

    private void updateWindowTitle() {
        String baseTitle = "ChatX - " + (username.isEmpty() ? "简易聊天室" : username);
        setTitle(unreadCount > 0 ? "(" + unreadCount + " 条未读) " + baseTitle : baseTitle);
    }

    private void requestTaskbarAttention() {
        try {
            if (Taskbar.isTaskbarSupported()) {
                Taskbar taskbar = Taskbar.getTaskbar();
                if (taskbar.isSupported(Taskbar.Feature.USER_ATTENTION_WINDOW)) {
                    taskbar.requestWindowUserAttention(this);
                } else if (taskbar.isSupported(Taskbar.Feature.USER_ATTENTION)) {
                    taskbar.requestUserAttention(true, false);
                }
            }
        } catch (UnsupportedOperationException | SecurityException ignored) {
        }
    }

    // ==================== ServerListener ====================

    @Override
    public void onAuthSuccess(String message) {
        this.username = extractUsername(message);
        updateWindowTitle();
        appendSystem(message);
        statusLabel.setText("已连接：" + username);
    }

    @Override
    public void onAuthFail(String message) {
        appendSystem(message);
    }

    @Override
    public void onMessage(String message) {
        SoundUtil.beep();
        registerUnreadMessage();
        boolean priv = message.contains("[私聊]");
        Color bg = priv ? UiStyle.PRIVATE_BUBBLE : UiStyle.OTHER_BUBBLE;
        addBubble(message, bg, ChatBubble.Side.LEFT);
        statusLabel.setText("已连接：" + username);
    }

    @Override
    public void onSelfMessage(String message) {
        addBubble(message, UiStyle.SELF_BUBBLE, ChatBubble.Side.RIGHT);
        statusLabel.setText("已连接：" + username);
    }

    @Override
    public void onSystemMessage(String message) {
        if (isPresenceMessage(message)) {
            addPresenceNotice(message, message.endsWith(" 进入聊天室。"));
        } else {
            addBubble(formatSystemMessage(message), UiStyle.SYSTEM_BUBBLE, ChatBubble.Side.LEFT);
        }
        statusLabel.setText("已连接：" + username);
    }

    @Override
    public void onHistory(String message) {
        if (isPresenceMessage(message)) {
            addPresenceNotice(message, message.endsWith(" 进入聊天室。"));
            return;
        }
        boolean self = isSelfMessage(message);
        boolean priv = message.contains("[私聊]");
        Color bg = self ? UiStyle.SELF_BUBBLE : priv ? UiStyle.PRIVATE_BUBBLE : UiStyle.OTHER_BUBBLE;
        addBubble(message, bg, self ? ChatBubble.Side.RIGHT : ChatBubble.Side.LEFT);
    }

    @Override
    public void onUserList(String[] users) {
        String sel = userList.getSelectedValue();
        userListModel.clear();
        for (String u : users) userListModel.addElement(u);
        if (sel != null) {
            for (int i = 0; i < userListModel.size(); i++)
                if (userListModel.get(i).equals(sel)) { userList.setSelectedIndex(i); break; }
        }
    }

    @Override
    public void onDisconnected(String reason) {
        appendSystem(reason);
        JOptionPane.showMessageDialog(this, reason, "连接断开", JOptionPane.INFORMATION_MESSAGE);
        dispose();
    }

    public void appendSystem(String message) {
        addBubble(formatSystemMessage(message), UiStyle.SYSTEM_BUBBLE, ChatBubble.Side.LEFT);
    }

    private String withTimestamp(String message) {
        if (message != null && message.matches("^\\[\\d{2}:\\d{2}:\\d{2}\\].*")) {
            return message;
        }
        return "[" + LocalTime.now().format(TIME_FMT) + "] " + message;
    }

    private String formatSystemMessage(String message) {
        String timestamped = withTimestamp(message);
        String timestamp = timestamped.substring(0, 10);
        String content = timestamped.substring(10).trim();
        if (content.startsWith("[系统]")) {
            return timestamp + " " + content;
        }
        return timestamp + " [系统] " + content;
    }

    // ==================== 用户列表渲染器 ====================

    private static class UserListCellRenderer extends JPanel implements javax.swing.ListCellRenderer<String> {
        private final JLabel label = new JLabel();
        private final JLabel dot = new JLabel("在线");

        UserListCellRenderer() {
            setLayout(new BorderLayout(8, 0));
            setOpaque(true);
            setBorder(BorderFactory.createEmptyBorder(4, 12, 4, 12));
            dot.setFont(UiStyle.font(Font.BOLD, 11));
            dot.setForeground(UiStyle.SUCCESS);
            add(dot, BorderLayout.WEST);
            label.setFont(UiStyle.font(Font.PLAIN, 14));
            add(label, BorderLayout.CENTER);
        }

        @Override
        public Component getListCellRendererComponent(JList<? extends String> list, String value,
                                                       int index, boolean sel, boolean focus) {
            label.setText(value);
            label.setToolTipText(value);
            if (sel) {
                setBackground(UiStyle.PRIMARY);
                label.setForeground(UiStyle.ON_PRIMARY);
                dot.setForeground(UiStyle.ON_PRIMARY);
            } else {
                setBackground(UiStyle.USER_LIST_BG);
                label.setForeground(UiStyle.TEXT);
                dot.setForeground(UiStyle.SUCCESS);
            }
            return this;
        }
    }

    // ==================== 辅助类 ====================

    private static class BoxLayoutY extends javax.swing.BoxLayout {
        BoxLayoutY(java.awt.Container target) { super(target, javax.swing.BoxLayout.Y_AXIS); }
    }

    @FunctionalInterface
    private interface DocAction { void run(); }

    private static class SimpleDocListener implements javax.swing.event.DocumentListener {
        private final DocAction action;
        SimpleDocListener(DocAction a) { this.action = a; }
        @Override public void insertUpdate(javax.swing.event.DocumentEvent e) { action.run(); }
        @Override public void removeUpdate(javax.swing.event.DocumentEvent e) { action.run(); }
        @Override public void changedUpdate(javax.swing.event.DocumentEvent e) { action.run(); }
    }

    @FunctionalInterface
    private interface LDAction { void run(); }

    private static class SimpleListDataListener implements javax.swing.event.ListDataListener {
        private final LDAction action;
        SimpleListDataListener(LDAction a) { this.action = a; }
        @Override public void intervalAdded(javax.swing.event.ListDataEvent e) { action.run(); }
        @Override public void intervalRemoved(javax.swing.event.ListDataEvent e) { action.run(); }
        @Override public void contentsChanged(javax.swing.event.ListDataEvent e) { action.run(); }
    }
}
