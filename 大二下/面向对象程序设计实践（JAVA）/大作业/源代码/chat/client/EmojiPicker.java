/*
提供表情弹出面板
插入表情到输入框
*/

package chat.client;

import javax.swing.JButton;
import javax.swing.JPopupMenu;
import javax.swing.JTextField;
import javax.swing.plaf.basic.BasicButtonUI;
import java.awt.Color;
import java.awt.Font;
import java.awt.GridLayout;
import java.awt.event.ActionEvent;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * 表情选择器 — 点击按钮弹出表情网格，选择后插入到输入框光标位置。
 */
public class EmojiPicker {
    private static final String[] UNICODE_EMOJIS = {
            "😊", "😂", "😍", "😎", "🤔",
            "😢", "😡", "👍", "👏", "🎉",
            "✨", "🎂", "♥", "☺", "☹"
    };
    private static final String[] TEXT_EMOJIS = {
            ":)", ":D", ";)", ":P", ":(",
            "^_^", "T_T", "<3", "LOL", "OK"
    };

    private EmojiPicker() {}

    public static JPopupMenu create(JTextField inputField) {
        Font emojiFont = new Font(Font.DIALOG, Font.PLAIN, 18);
        List<String> available = new ArrayList<>();
        for (String emoji : UNICODE_EMOJIS) {
            if (emojiFont.canDisplayUpTo(emoji) == -1) {
                available.add(emoji);
            }
        }
        available.addAll(Arrays.asList(TEXT_EMOJIS));

        JPopupMenu menu = new JPopupMenu();
        menu.setLayout(new GridLayout(0, 5, 4, 4));
        menu.setBackground(UiStyle.CARD);
        menu.setBorder(javax.swing.BorderFactory.createCompoundBorder(
                UiStyle.roundedBorder(),
                javax.swing.BorderFactory.createEmptyBorder(8, 8, 8, 8)
        ));

        for (String emoji : available) {
            JButton btn = new JButton(emoji);
            btn.setUI(new BasicButtonUI());
            btn.setFont(emojiFont);
            btn.setForeground(UiStyle.TEXT);
            btn.setBackground(UiStyle.SURFACE);
            btn.setFocusPainted(false);
            btn.setOpaque(true);
            btn.setBorder(javax.swing.BorderFactory.createEmptyBorder(7, 9, 7, 9));
            btn.addActionListener((ActionEvent e) -> {
                int pos = inputField.getCaretPosition();
                String text = inputField.getText();
                String newText = text.substring(0, pos) + emoji + text.substring(pos);
                inputField.setText(newText);
                inputField.setCaretPosition(pos + emoji.length());
                menu.setVisible(false);
                inputField.requestFocus();
            });
            btn.addMouseListener(new java.awt.event.MouseAdapter() {
                @Override
                public void mouseEntered(java.awt.event.MouseEvent e) {
                    btn.setBackground(UiStyle.SURFACE_HOVER);
                }

                @Override
                public void mouseExited(java.awt.event.MouseEvent e) {
                    btn.setBackground(UiStyle.SURFACE);
                }
            });
            menu.add(btn);
        }
        return menu;
    }
}
