"""
Unit Tests for ARIA V2 - Tools must really do what they report.
"""
import sqlite3
import sys
import types
import urllib.request
import pytest
from core.schemas import TaskStatus
from storage.supabase import storage_adapter
from tools.browser.browser_tools import BrowserSearchTool
from tools.communication.email_tools import ListEmailsTool
from tools.media.media_tools import MediaVolumeControlTool
from tools.productivity.calendar_tools import GoogleAuthHelper
from tools.productivity.task_tools import CompleteTaskTool, DeleteTaskTool

USER = "effects_user"

def titles(status):
    return [t.title for t in storage_adapter.get_tasks(status=status, user_id=USER)]

# --- Tasks ---
def test_task_complete_updates_storage():
    storage_adapter.add_task("Buy milk", user_id=USER)
    assert "marked as completed" in CompleteTaskTool().execute("milk", user_id=USER)
    assert titles("pending") == []
    assert titles("completed") == ["Buy milk"]

def test_task_delete_removes_only_that_task():
    storage_adapter.add_task("Buy milk", user_id=USER)
    storage_adapter.add_task("Call bank", user_id=USER)
    assert "removed" in DeleteTaskTool().execute("Buy milk", user_id=USER)
    assert titles(None) == ["Call bank"]

def test_ambiguous_task_changes_nothing():
    storage_adapter.add_task("Email Ravi", user_id=USER)
    storage_adapter.add_task("Email Sita", user_id=USER)
    assert "matches 2 tasks" in DeleteTaskTool().execute("email", user_id=USER)
    assert "matches 2 tasks" in CompleteTaskTool().execute("email", user_id=USER)
    assert len(titles("pending")) == 2

def test_missing_task_and_other_users_task_are_not_touched():
    storage_adapter.add_task("Private task", user_id="someone_else")
    assert "Could not find" in DeleteTaskTool().execute("Private task", user_id=USER)
    assert "Could not find" in CompleteTaskTool().execute("Private task", user_id=USER)
    assert len(storage_adapter.get_tasks(user_id="someone_else")) == 1

@pytest.mark.parametrize("rows,expected", [([{"id": "x"}], True), ([], False)])
def test_cloud_task_changes_report_real_result(monkeypatch, rows, expected):
    class Response:
        status_code = 200
        text = ""
        def json(self):
            return rows
    class Client:
        def __init__(self, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def patch(self, *args, **kwargs): return Response()
        def delete(self, *args, **kwargs): return Response()
    monkeypatch.setattr(storage_adapter, "_should_use_supabase_for_user_op", lambda token: True)
    monkeypatch.setattr("storage.supabase.httpx.Client", Client)
    assert storage_adapter.update_task_status("x", TaskStatus.COMPLETED, USER, "jwt") is expected
    assert storage_adapter.delete_task("x", USER, "jwt") is expected

# --- Volume ---
@pytest.fixture
def volume(monkeypatch):
    """Simulates the Windows master volume: 2% per key press, clamped to 0-100."""
    state = {"level": 70}
    def press(key, presses=1, **kwargs):
        step = {"volumeup": 2, "volumedown": -2}.get(key, 0)
        state["level"] = max(0, min(100, state["level"] + step * presses))
    monkeypatch.setitem(sys.modules, "pyautogui", types.SimpleNamespace(press=press))
    return state

@pytest.mark.parametrize("level", [0, 30, 50, 100])
def test_volume_set_reaches_level(volume, level):
    assert MediaVolumeControlTool().execute(action="set", level=level) == f"Volume set to {level}%, sir."
    assert volume["level"] == level

def test_volume_up_and_down_match_the_reply(volume):
    MediaVolumeControlTool().execute(action="up", level=20)
    assert volume["level"] == 90
    MediaVolumeControlTool().execute(action="down", level=40)
    assert volume["level"] == 50

def test_volume_failure_is_reported(monkeypatch):
    monkeypatch.setitem(sys.modules, "pyautogui", None)
    tool = MediaVolumeControlTool()
    assert tool.verify(tool.execute(action="set", level=50)) is False

# --- Gmail ---
def test_gmail_list_returns_email_details(monkeypatch):
    class Call:
        def __init__(self, data): self.data = data
        def execute(self): return self.data
    class Messages:
        def list(self, **kwargs): return Call({"messages": [{"id": "1"}]})
        def get(self, **kwargs):
            return Call({"snippet": "Let&#39;s meet", "payload": {"headers": [
                {"name": "From", "value": "Ravi <ravi@example.com>"},
                {"name": "Subject", "value": "Project review"},
                {"name": "Date", "value": "Mon, 28 Dec 2026"}]}})
    service = types.SimpleNamespace(users=lambda: types.SimpleNamespace(messages=lambda: Messages()))
    monkeypatch.setattr(GoogleAuthHelper, "get_credentials", classmethod(lambda cls: object()))
    monkeypatch.setitem(sys.modules, "googleapiclient", types.ModuleType("googleapiclient"))
    discovery = types.ModuleType("googleapiclient.discovery")
    discovery.build = lambda *args, **kwargs: service
    monkeypatch.setitem(sys.modules, "googleapiclient.discovery", discovery)
    result = ListEmailsTool().execute()
    for text in ("Project review", "ravi@example.com", "Let's meet", "UNTRUSTED"):
        assert text in result

def test_google_sign_in_asks_for_gmail_read_access():
    assert "https://www.googleapis.com/auth/gmail.readonly" in GoogleAuthHelper.SCOPES

# --- Web search ---
def fake_page(monkeypatch, body):
    class Page:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self): return body.encode()
    monkeypatch.setattr(urllib.request, "urlopen", lambda *args, **kwargs: Page())

def test_search_failure_is_reported(monkeypatch):
    def offline(*args, **kwargs):
        raise OSError("no internet")
    monkeypatch.setattr(urllib.request, "urlopen", offline)
    tool = BrowserSearchTool()
    result = tool.execute("python")
    assert result.startswith("Failed to search")
    assert tool.verify(result) is False

def test_search_with_no_results_says_so(monkeypatch):
    fake_page(monkeypatch, "<html></html>")
    assert "No web results found" in BrowserSearchTool().execute("python")

def test_search_returns_results(monkeypatch):
    pytest.importorskip("bs4")
    fake_page(monkeypatch, '<a class="result__snippet">Python is a language</a>')
    assert "Python is a language" in BrowserSearchTool().execute("python")
