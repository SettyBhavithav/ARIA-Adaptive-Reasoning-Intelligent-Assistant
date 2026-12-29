# ARIA V2 — Tool Reference

ARIA has **32 tools** in **10 families**. They are registered in `tools/__init__.py`.

## 1. Tool Execution Engine
All tools inherit from `BaseTool` (`tools/base_tool.py`) and run through `ToolRegistry` (`tools/registry.py`).
- **Pydantic validation:** typed schemas for all input arguments.
- **Timeout:** each tool runs in a thread pool with a 20-second default limit and one retry.
- **Policy check:** every call goes through `policy_engine` (Levels 0–4) first.
- **Confirmation:** Level 3 and Level 4 tools need your confirmation, unless it is turned off in `.env`.
- **Audit log:** each call records its arguments, status and result.

---

## 2. Tool Inventory

### 1. System (`tools/system/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `system_get_stats` | Level 1 | Fetches real-time CPU, RAM, Battery, and Disk usage from the operating system. |
| `system_lock_workstation` | Level 4 | Locks the Windows desktop session. |
| `system_shutdown` | Level 4 | Initiates a safe shutdown of the computer. |
| `system_minimize_all` | Level 2 | Minimizes all windows to reveal the desktop. |
| `system_open_app` | Level 2 | Opens an approved Windows app on the user's screen: chrome, edge, firefox, vs code, notepad, calculator, paint, file explorer, word, excel, powerpoint, spotify, whatsapp, discord, settings. |

### 2. Media (`tools/media/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `media_toggle_play_pause` | Level 2 | Plays, pauses, or resumes active media playback. |
| `media_next_track` | Level 2 | Skips to the next track on Spotify or active media player. |
| `media_previous_track` | Level 2 | Plays the previous track on Spotify or active media player. |
| `media_mute_volume` | Level 2 | Mutes or unmutes the Windows audio system. |
| `media_volume_up` | Level 2 | Increases system volume. |
| `media_volume_down` | Level 2 | Decreases system volume. |
| `media_volume_control` | Level 2 | Controls or adjusts the system audio volume level. |

### 3. Tasks (`tools/productivity/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `task_add` | Level 2 | Adds a new goal or reminder to your persistent to-do list. |
| `task_list` | Level 1 | Lists all currently pending tasks and to-dos. |
| `task_clear` | Level 3 | Clears all tasks from your list. |
| `task_complete` | Level 2 | Marks an active task as completed. |
| `task_delete` | Level 3 | Removes a specific task from your to-do list. |

### 4. Calendar (`tools/productivity/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `productivity_calendar_list` | Level 1 | Fetches your upcoming appointments and events from Google Calendar. |
| `productivity_calendar_create` | Level 3 | Creates a new event or appointment on your Google Calendar. |

### 5. Gmail (`tools/communication/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `communication_gmail_list` | Level 1 | Searches and lists recent emails from your Gmail inbox. |
| `communication_gmail_send` | Level 3 | Drafts or sends a formal email via Gmail API with user confirmation. |

### 6. WhatsApp (`tools/communication/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `whatsapp_send_file` | Level 3 | Dispatches a local file to a contact via WhatsApp Desktop. |

### 7. Browser (`tools/browser/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `browser_search` | Level 1 | Searches the live web for factual information, current events, or documentation. |
| `browser_navigate` | Level 2 | Navigates headless browser to a URL and inspects the webpage content. |
| `browser_scrape` | Level 2 | Navigates headless Chromium to a URL, extracts visible text, and summarizes it safely. |
| `browser_open` | Level 2 | Opens a website on the user's screen in their default browser. Use this when the user asks to open, visit, or go to a website. It does not read the page. |

### 8. Vision (`tools/vision/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `vision_analyze_screen` | Level 1 | Captures the user's desktop screen and performs visual reasoning or error diagnosis. |
| `multimodal_audio_vision` | Level 1 | Captures a screenshot and 5 seconds of ambient audio, sending both to a multimodal model (Nemotron Nano Omni). |

### 9. YouTube (`tools/youtube/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `youtube_play_video` | Level 2 | Searches and plays a video on YouTube in your default browser. |
| `youtube_summarize_transcript` | Level 1 | Downloads English subtitle transcripts for a YouTube video and creates a bullet-point summary. |

### 10. Files (`tools/files/`)
| Tool Name | Risk Level | Description |
|---|---|---|
| `files_list_recent` | Level 1 | Searches for recent files in your Downloads, Desktop, or Documents folders. |
| `files_list_directory` | Level 1 | Safely lists files and folders inside an approved local directory. |
