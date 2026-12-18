/*
自定义聊天气泡组件
控制左右对齐、圆角、阴影和气泡大小
*/

package chat.client;

import javax.swing.BorderFactory;
import javax.swing.JPanel;
import javax.swing.JTextArea;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Component;
import java.awt.Container;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;

/**
 * 聊天气泡组件 — 圆角 + 阴影 + 对齐。
 */
public class ChatBubble extends JPanel {
    private static final int ARC = 16;
    private static final int MIN_WIDTH = 110;
    private static final int MAX_WIDTH = 520;

    private final Color bg;
    private final String text;

    public enum Side { LEFT, RIGHT }

    public ChatBubble(String text, Color bg, Side side) {
        super(new BorderLayout());
        this.bg = bg;
        this.text = text;
        setOpaque(false);

        JTextArea textArea = new JTextArea(text);
        textArea.setEditable(false);
        textArea.setLineWrap(true);
        textArea.setWrapStyleWord(true);
        textArea.setFont(UiStyle.messageFont(Font.PLAIN, 15));
        textArea.setForeground(UiStyle.TEXT);
        textArea.setOpaque(false);
        textArea.setBorder(BorderFactory.createEmptyBorder(9, 12, 9, 12));

        FontMetrics metrics = textArea.getFontMetrics(textArea.getFont());
        int contentWidth = 0;
        for (String line : text.split("\\R", -1)) {
            contentWidth = Math.max(contentWidth, metrics.stringWidth(line));
        }
        int prefWidth = Math.max(MIN_WIDTH, Math.min(contentWidth + 30, MAX_WIDTH));
        textArea.setSize(prefWidth, Short.MAX_VALUE);
        int prefHeight = textArea.getPreferredSize().height;
        textArea.setPreferredSize(new Dimension(prefWidth, prefHeight));

        JPanel wrapper = new JPanel(new FlowLayout(side == Side.RIGHT ? FlowLayout.RIGHT : FlowLayout.LEFT, 0, 0));
        wrapper.setOpaque(false);
        wrapper.add(textArea);
        add(wrapper, BorderLayout.CENTER);
    }

    public String getText() {
        return text;
    }

    @Override
    protected void paintComponent(Graphics g) {
        Graphics2D g2 = (Graphics2D) g.create();

        // 先找到内部的 JTextArea 获取实际气泡尺寸
        Component innerText = findInnerTextArea(this);
        int bw = getWidth();
        int bh = getHeight();
        int margin = 4;

        if (innerText != null) {
            // innerText 在 wrapper 里，wrapper 在 this 里
            Container wrapper = innerText.getParent();
            int textX = innerText.getX() + wrapper.getX();
            int textY = innerText.getY() + wrapper.getY();
            // 气泡比文字区域稍大
            bw = innerText.getWidth() + margin * 2;
            bh = innerText.getHeight() + margin * 2;
            // 阴影
            UiStyle.paintShadow(g2, textX - margin +1, textY - margin +1, bw, bh, ARC);
            // 气泡背景
            UiStyle.paintRoundedRect(g2, bg, textX - margin, textY - margin, bw, bh, ARC);
        } else {
            UiStyle.paintShadow(g2, 1, 1, bw, bh, ARC);
            UiStyle.paintRoundedRect(g2, bg, 0, 0, bw, bh, ARC);
        }

        g2.dispose();
    }

    private static Component findInnerTextArea(Container container) {
        for (Component c : container.getComponents()) {
            if (c instanceof JTextArea && !(c.getParent() instanceof ChatBubble)) {
                return c;
            }
            if (c instanceof Container) {
                Component found = findInnerTextArea((Container) c);
                if (found != null) return found;
            }
        }
        return null;
    }
}
