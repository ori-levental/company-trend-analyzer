import ctypes
import platform
import subprocess
from rich.console import Console


class WindowManager:
    @staticmethod
    def setup_split_screen(driver=None):
        """
        Arranges the screen: browser on the left, terminal on the right.
        Silences system errors when running inside IDEs like PyCharm.
        """
        if platform.system() != "Windows":
            return

        try:
            user32 = ctypes.windll.user32
            screen_width = user32.GetSystemMetrics(0)
            screen_height = user32.GetSystemMetrics(1)

            half_width = screen_width // 2

            # 1. Arrange Terminal (Right)
            try:
                cols = int(half_width / 9)
                lines = int(screen_height / 18)

                # Use subprocess to silence stdout/stderr
                # Prevents "The screen cannot be set..." errors in PyCharm
                cmd = f"mode con: cols={cols} lines={lines}"
                subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

                # Physically move the window (only works on external consoles)
                kernel32 = ctypes.windll.kernel32
                hwnd = kernel32.GetConsoleWindow()
                if hwnd:
                    user32.MoveWindow(hwnd, half_width, 0, half_width, screen_height, True)
            except Exception:
                pass

            # 2. Arrange Browser (Left)
            if driver:
                try:
                    driver.set_window_position(0, 0)
                    driver.set_window_size(half_width, screen_height)
                except Exception:
                    pass

            # Notify user
            try:
                console = Console()
                console.print(f"[bold green]🖥️ Split Screen Initialized[/bold green]")
            except:
                pass

        except Exception:
            pass