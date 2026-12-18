/*
负责消息提示音开关和播放
*/

package chat.client;

import java.awt.Toolkit;

/**
 * 通知音工具 — 收到新消息时播放短促提示音。
 */
public final class SoundUtil {
    private static volatile boolean enabled = true;

    private SoundUtil() {}

    public static void setEnabled(boolean enabled) {
        SoundUtil.enabled = enabled;
    }

    public static boolean isEnabled() {
        return enabled;
    }

    /**
     * 播放短促提示音（系统默认 beep 音）。
     */
    public static void beep() {
        if (enabled) {
            Toolkit.getDefaultToolkit().beep();
        }
    }
}
