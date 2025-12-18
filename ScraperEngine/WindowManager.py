import ctypes
import platform
import subprocess  # <--- שינוי חשוב להשתקה
from rich.console import Console


class WindowManager:
    @staticmethod
    def setup_split_screen(driver=None):
        """
        מסדר את המסך: דפדפן משמאל, טרמינל מימין.
        משתיק שגיאות מערכת אם רצים בתוך PyCharm.
        """
        if platform.system() != "Windows":
            return

        try:
            user32 = ctypes.windll.user32
            screen_width = user32.GetSystemMetrics(0)
            screen_height = user32.GetSystemMetrics(1)

            half_width = screen_width // 2

            # 1. סידור הטרמינל (ימין)
            try:
                cols = int(half_width / 9)
                lines = int(screen_height / 18)

                # השינוי: שימוש ב-subprocess כדי להשתיק את הפלט (stdout/stderr)
                # כך השגיאה "The screen cannot be set..." לא תופיע ב-PyCharm
                cmd = f"mode con: cols={cols} lines={lines}"
                subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

                # הזזה פיזית של החלון (עובד רק בחלונות חיצוניים)
                kernel32 = ctypes.windll.kernel32
                hwnd = kernel32.GetConsoleWindow()
                if hwnd:
                    user32.MoveWindow(hwnd, half_width, 0, half_width, screen_height, True)
            except Exception:
                pass

                # 2. סידור הדפדפן (שמאל)
            if driver:
                try:
                    driver.set_window_position(0, 0)
                    driver.set_window_size(half_width, screen_height)
                except Exception:
                    pass

            # הודעה יפה למשתמש
            try:
                console = Console()
                console.print(f"[bold green]🖥️ Split Screen Initialized[/bold green]")
            except:
                pass

        except Exception:
            pass