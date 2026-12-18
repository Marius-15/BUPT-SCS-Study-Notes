/*
统一管理颜色、字体、按钮、输入框、阴影、渐变等界面样式
*/

package chat.client;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTextField;
import javax.swing.UIManager;
import javax.swing.border.Border;
import javax.swing.plaf.basic.BasicButtonUI;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.Font;
import java.awt.GradientPaint;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.event.FocusAdapter;
import java.awt.event.FocusEvent;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;

public final class UiStyle {
    // 明亮浅粉主题：奶油粉白、樱花粉、柔和玫瑰
    public static final Color BACKGROUND = new Color(255, 247, 249);
    public static final Color CARD = new Color(255, 253, 253);
    public static final Color BORDER = new Color(238, 207, 216);
    public static final Color SURFACE = new Color(251, 232, 237);
    public static final Color SURFACE_HOVER = new Color(247, 215, 224);

    // 主色：清透柔和玫瑰粉
    public static final Color PRIMARY = new Color(211, 139, 158);
    public static final Color PRIMARY_DARK = new Color(187, 112, 133);
    public static final Color PRIMARY_LIGHT = new Color(239, 190, 203);
    public static final Color GRADIENT_START = new Color(218, 145, 164);
    public static final Color GRADIENT_END = new Color(196, 151, 184);

    // 文字
    public static final Color TEXT = new Color(76, 50, 59);
    public static final Color TEXT_SECONDARY = new Color(111, 72, 84);
    public static final Color MUTED = new Color(151, 111, 122);
    public static final Color ON_PRIMARY = new Color(255, 253, 253);
    public static final Color HEADER_BADGE = new Color(255, 253, 253, 52);

    // 气泡
    public static final Color SELF_BUBBLE = new Color(250, 216, 225);
    public static final Color OTHER_BUBBLE = new Color(255, 253, 253);
    public static final Color SYSTEM_BUBBLE = new Color(248, 235, 239);
    public static final Color PRIVATE_BUBBLE = new Color(239, 225, 247);
    public static final Color JOIN_NOTICE = new Color(244, 224, 235);
    public static final Color LEAVE_NOTICE = new Color(244, 233, 235);

    // 其他
    public static final Color SUCCESS = new Color(183, 125, 159);
    public static final Color DANGER = new Color(194, 91, 111);
    public static final Color WARNING = new Color(196, 145, 91);
    public static final Color UNREAD = new Color(204, 100, 126);
    public static final Color JOIN_TEXT = new Color(135, 82, 112);
    public static final Color USER_LIST_BG = new Color(255, 249, 251);
    public static final Color SHADOW = new Color(157, 99, 117, 22);

    private static final int ROUND = 12;
    private static final String FONT_FAMILY = "Microsoft YaHei UI";
    private static final Font BASE_FONT = new Font(FONT_FAMILY, Font.PLAIN, 15);
    private static final Font TITLE_FONT = new Font(FONT_FAMILY, Font.BOLD, 24);
    private static final Font SUBTITLE_FONT = new Font(FONT_FAMILY, Font.PLAIN, 14);
    private static final Font SMALL_FONT = new Font(FONT_FAMILY, Font.PLAIN, 13);

    private UiStyle() {}

    public static void useSystemLookAndFeel() {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception ignored) {
        }
        UIManager.put("Label.font", BASE_FONT);
        UIManager.put("Button.font", BASE_FONT);
        UIManager.put("OptionPane.messageFont", BASE_FONT);
        UIManager.put("OptionPane.buttonFont", BASE_FONT);
        UIManager.put("ToolTip.font", SMALL_FONT);
        UIManager.put("Panel.background", BACKGROUND);
        UIManager.put("OptionPane.background", CARD);
        UIManager.put("TextField.background", CARD);
        UIManager.put("PasswordField.background", CARD);
    }

    // ==================== 标签 ====================

    public static JLabel title(String text) {
        JLabel label = new JLabel(text);
        label.setFont(TITLE_FONT);
        label.setForeground(ON_PRIMARY);
        return label;
    }

    public static JLabel subtitle(String text) {
        JLabel label = new JLabel(text);
        label.setFont(SUBTITLE_FONT);
        label.setForeground(new Color(ON_PRIMARY.getRed(), ON_PRIMARY.getGreen(), ON_PRIMARY.getBlue(), 215));
        return label;
    }

    public static JLabel sectionTitle(String text) {
        JLabel label = new JLabel(text);
        label.setFont(font(Font.BOLD, 13));
        label.setForeground(TEXT_SECONDARY);
        return label;
    }

    public static JLabel helperText(String text) {
        JLabel label = new JLabel(text);
        label.setFont(SMALL_FONT);
        label.setForeground(MUTED);
        return label;
    }

    public static Font font(int style, int size) {
        return new Font(FONT_FAMILY, style, size);
    }

    public static Font messageFont(int style, int size) {
        return new Font(Font.DIALOG, style, size);
    }

    // ==================== 输入框 ====================

    public static void textField(JTextField field) {
        field.setFont(BASE_FONT);
        field.setForeground(TEXT);
        field.setBackground(CARD);
        field.setOpaque(true);
        field.setPreferredSize(new Dimension(220, 40));
        field.setBorder(BorderFactory.createCompoundBorder(
                roundedBorder(BORDER, 8),
                BorderFactory.createEmptyBorder(8, 12, 8, 12)
        ));
        field.addFocusListener(new FocusAdapter() {
            @Override
            public void focusGained(FocusEvent e) {
                field.setBorder(BorderFactory.createCompoundBorder(
                        roundedBorder(PRIMARY_LIGHT, 8),
                        BorderFactory.createEmptyBorder(8, 12, 8, 12)
                ));
            }

            @Override
            public void focusLost(FocusEvent e) {
                field.setBorder(BorderFactory.createCompoundBorder(
                        roundedBorder(BORDER, 8),
                        BorderFactory.createEmptyBorder(8, 12, 8, 12)
                ));
            }
        });
    }

    // ==================== 按钮 ====================

    public static void primaryButton(JButton button) {
        button.setUI(new BasicButtonUI());
        button.setFont(font(Font.BOLD, 14));
        button.setForeground(ON_PRIMARY);
        button.setBackground(PRIMARY);
        button.setFocusPainted(false);
        button.setOpaque(true);
        button.setContentAreaFilled(true);
        button.setBorder(BorderFactory.createEmptyBorder(10, 28, 10, 28));
        button.setCursor(new java.awt.Cursor(java.awt.Cursor.HAND_CURSOR));
        hoverBackground(button, PRIMARY, PRIMARY_DARK);
    }

    public static void secondaryButton(JButton button) {
        button.setUI(new BasicButtonUI());
        button.setFont(font(Font.PLAIN, 13));
        button.setForeground(TEXT_SECONDARY);
        button.setBackground(SURFACE);
        button.setFocusPainted(false);
        button.setOpaque(true);
        button.setContentAreaFilled(true);
        button.setBorder(BorderFactory.createCompoundBorder(
                roundedBorder(BORDER, 6),
                BorderFactory.createEmptyBorder(6, 14, 6, 14)
        ));
        button.setCursor(new java.awt.Cursor(java.awt.Cursor.HAND_CURSOR));
        hoverBackground(button, SURFACE, SURFACE_HOVER);
    }

    public static void ghostButton(JButton button) {
        button.setFont(font(Font.PLAIN, 13));
        button.setForeground(MUTED);
        button.setFocusPainted(false);
        button.setContentAreaFilled(false);
        button.setBorder(null);
        button.setCursor(new java.awt.Cursor(java.awt.Cursor.HAND_CURSOR));
        button.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseEntered(MouseEvent e) {
                button.setForeground(PRIMARY);
            }

            @Override
            public void mouseExited(MouseEvent e) {
                button.setForeground(MUTED);
            }
        });
    }

    public static void dangerButton(JButton button) {
        secondaryButton(button);
        button.setForeground(DANGER);
        button.setToolTipText("退出聊天室");
    }

    // ==================== 卡片 ====================

    public static void card(JPanel panel) {
        panel.setBackground(CARD);
        panel.setBorder(compositeBorder());
    }

    // ==================== 渐变头部 ====================

    /**
     * 创建一个渐变背景的 header 面板，将给定组件包裹在内部。
     */
    public static JPanel gradientHeader(JComponent... children) {
        JPanel panel = new JPanel(null) {
            @Override
            protected void paintComponent(Graphics g) {
                Graphics2D g2 = (Graphics2D) g.create();
                g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
                g2.setPaint(new GradientPaint(0, 0, GRADIENT_START, getWidth(), 0, GRADIENT_END));
                g2.fillRoundRect(0, 0, getWidth(), getHeight(), ROUND, ROUND);
                g2.dispose();
            }
        };
        panel.setOpaque(false);
        panel.setLayout(new java.awt.BorderLayout(16, 4));
        panel.setBorder(BorderFactory.createEmptyBorder(14, 24, 14, 24));

        for (JComponent child : children) {
            child.setOpaque(false);
            panel.add(child, java.awt.BorderLayout.CENTER);
        }
        return panel;
    }

    // ==================== 内边距 ====================

    public static void pad(JComponent component, int top, int left, int bottom, int right) {
        component.setBorder(BorderFactory.createEmptyBorder(top, left, bottom, right));
    }

    // ==================== 边框 ====================

    public static Border roundedBorder() {
        return roundedBorder(BORDER, 8);
    }

    private static Border roundedBorder(Color color, int radius) {
        return new Border() {
            @Override
            public void paintBorder(java.awt.Component c, Graphics g, int x, int y, int width, int height) {
                Graphics2D g2 = (Graphics2D) g.create();
                g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
                g2.setColor(color);
                g2.drawRoundRect(x, y, width - 1, height - 1, radius, radius);
                g2.dispose();
            }

            @Override
            public java.awt.Insets getBorderInsets(java.awt.Component c) {
                return new java.awt.Insets(1, 1, 1, 1);
            }

            @Override
            public boolean isBorderOpaque() {
                return true;
            }
        };
    }

    private static Border compositeBorder() {
        return BorderFactory.createCompoundBorder(roundedBorder(BORDER, 10),
                BorderFactory.createEmptyBorder(20, 24, 20, 24));
    }

    private static void hoverBackground(JButton button, Color normal, Color hover) {
        button.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseEntered(MouseEvent e) {
                if (button.isEnabled()) {
                    button.setBackground(hover);
                }
            }

            @Override
            public void mouseExited(MouseEvent e) {
                button.setBackground(normal);
            }
        });
    }

    // ==================== 阴影辅助 ====================

    /**
     * 绘制阴影效果。调用方需在 paintComponent 中使用。
     */
    public static void paintShadow(Graphics2D g2, int x, int y, int w, int h, int arc) {
        for (int i = 0; i < 4; i++) {
            g2.setColor(new Color(SHADOW.getRed(), SHADOW.getGreen(), SHADOW.getBlue(), Math.max(4, 14 - i * 3)));
            g2.fillRoundRect(x + i, y + i + 2, w - i * 2, h - i * 2, arc, arc);
        }
    }

    public static void paintRoundedRect(Graphics2D g2, Color color, int x, int y, int w, int h, int arc) {
        g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g2.setColor(color);
        g2.fillRoundRect(x, y, w, h, arc, arc);
    }
}
