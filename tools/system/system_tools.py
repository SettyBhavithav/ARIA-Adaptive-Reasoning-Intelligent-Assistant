"""
ARIA V2 - System Diagnostic & Control Tools
"""
import os
import psutil
from pydantic import BaseModel, Field
from core.schemas import RiskLevel
from tools.base_tool import BaseTool

class EmptyArgs(BaseModel):
    pass

class SystemStatsTool(BaseTool):
    name = "system_get_stats"
    description = "Fetches real-time CPU, RAM, Battery, and Disk usage from the operating system."
    risk_level = RiskLevel.LEVEL_1
    args_schema = EmptyArgs

    def execute(self, **kwargs) -> str:
        cpu_usage = psutil.cpu_percent(interval=0.2)
        ram = psutil.virtual_memory()
        battery = psutil.sensors_battery()
        battery_info = "Desktop PC (Plugged In)"
        if battery:
            plugged = "Plugged In" if battery.power_plugged else "Discharged"
            battery_info = f"{battery.percent}% ({plugged})"
        disk = psutil.disk_usage('/')
        disk_free = disk.free / (1024**3)

        return (
            f"Sir, system diagnostics are as follows:\n"
            f"- CPU Load: {cpu_usage}%\n"
            f"- RAM Usage: {ram.percent}%\n"
            f"- Battery: {battery_info}\n"
            f"- Storage: {disk_free:.1f} GB available."
        )

class LockWorkstationTool(BaseTool):
    name = "system_lock_workstation"
    description = "Locks the Windows desktop session."
    risk_level = RiskLevel.LEVEL_4
    args_schema = EmptyArgs

    def execute(self, **kwargs) -> str:
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "I have locked the system, sir."

class ShutdownTool(BaseTool):
    name = "system_shutdown"
    description = "Initiates a safe shutdown of the computer."
    risk_level = RiskLevel.LEVEL_4
    args_schema = EmptyArgs

    def execute(self, **kwargs) -> str:
        os.system("shutdown /s /t 10")
        return "Initiating system shutdown in 10 seconds, sir."

# Approved apps only: spoken name -> what Windows is asked to start.
# To add an app, add a line here. Command prompts are left out on purpose.
APPROVED_APPS = {
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "firefox": "firefox.exe",
    "vs code": "vscode:",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "file explorer": "explorer.exe",
    "word": "winword.exe",
    "excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "spotify": "spotify:",
    "whatsapp": "whatsapp:",
    "discord": "discord:",
    "settings": "ms-settings:",
}

APP_ALIASES = {
    "google chrome": "chrome",
    "microsoft edge": "edge",
    "mozilla firefox": "firefox",
    "vscode": "vs code",
    "visual studio code": "vs code",
    "calc": "calculator",
    "explorer": "file explorer",
    "files": "file explorer",
    "microsoft word": "word",
    "microsoft excel": "excel",
    "microsoft powerpoint": "powerpoint",
    "windows settings": "settings",
}

class OpenAppArgs(BaseModel):
    app_name: str = Field(description=f"App to open. One of: {', '.join(APPROVED_APPS)}")

class OpenAppTool(BaseTool):
    name = "system_open_app"
    description = f"Opens an approved Windows app on the user's screen: {', '.join(APPROVED_APPS)}."
    risk_level = RiskLevel.LEVEL_2
    args_schema = OpenAppArgs

    def execute(self, app_name: str, **kwargs) -> str:
        name = " ".join(app_name.lower().split()).removesuffix(".exe").removesuffix(" app")
        name = APP_ALIASES.get(name, name)
        target = APPROVED_APPS.get(name)
        if not target:
            raise ValueError(f"'{app_name}' is not on the approved app list. Available: {', '.join(APPROVED_APPS)}")
        try:
            os.startfile(target)  # Windows only; never passes user text to a shell
        except (OSError, AttributeError) as e:
            raise RuntimeError(f"could not open {name}; it may not be installed ({e})") from e
        return f"Opening {name}, sir."

class MinimizeWindowsTool(BaseTool):
    name = "system_minimize_all"
    description = "Minimizes all windows to reveal the desktop."
    risk_level = RiskLevel.LEVEL_2
    args_schema = EmptyArgs

    def execute(self, **kwargs) -> str:
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "I have minimized all windows, sir."
        except Exception as e:
            return f"Unable to minimize windows: {e}"
