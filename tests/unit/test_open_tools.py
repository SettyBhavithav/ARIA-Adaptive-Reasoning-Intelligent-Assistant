"""
Unit Tests for ARIA V2 - Opening websites and apps on the user's screen.
"""
import os
import webbrowser
import pytest
from tools.registry import tool_registry

@pytest.fixture
def opened(monkeypatch):
    calls = []
    monkeypatch.setattr(webbrowser, "open", lambda url: calls.append(url) or True)
    monkeypatch.setattr(os, "startfile", lambda target: calls.append(target), raising=False)
    return calls

def run(tool, **args):
    return tool_registry.execute_tool(tool, args, user_id="open_user", channel="text")

@pytest.mark.parametrize("url,expected", [
    ("amazon.com", "https://amazon.com"),
    ("http://example.com/a?b=c", "http://example.com/a?b=c"),
    ("https://github.com/login", "https://github.com/login"),
    ("example.com:8080/x", "https://example.com:8080/x"),
])
def test_opens_website(opened, url, expected):
    assert "Opened" in run("browser_open", url=url)
    assert opened == [expected]

@pytest.mark.parametrize("url", [
    "", "amazon", "file:///C:/Windows/system.ini", "javascript:alert(1)", "ftp://example.com",
    "C:\\Windows\\notepad.exe", "https://google.com@evil.example", "ms-settings:privacy", "best phones.com",
])
def test_rejects_anything_that_is_not_a_web_address(opened, url):
    assert "not a full website address" in run("browser_open", url=url)
    assert opened == []

def test_reports_when_no_browser_opens(monkeypatch):
    monkeypatch.setattr(webbrowser, "open", lambda url: False)
    assert "no browser is available" in run("browser_open", url="amazon.com")

@pytest.mark.parametrize("name,target", [
    ("Chrome", "chrome.exe"), ("Google Chrome", "chrome.exe"), ("VS Code", "vscode:"),
    ("visual studio code", "vscode:"), ("notepad.exe", "notepad.exe"), ("Spotify app", "spotify:"),
])
def test_opens_approved_app(opened, name, target):
    assert "Opening" in run("system_open_app", app_name=name)
    assert opened == [target]

@pytest.mark.parametrize("name", ["cmd", "powershell", "chrome & shutdown /s", "C:\\bad.exe", ""])
def test_rejects_apps_not_on_the_list(opened, name):
    assert "not on the approved app list" in run("system_open_app", app_name=name)
    assert opened == []

def test_missing_app_is_reported(monkeypatch):
    def missing(target):
        raise FileNotFoundError(target)
    monkeypatch.setattr(os, "startfile", missing, raising=False)
    assert "may not be installed" in run("system_open_app", app_name="firefox")
