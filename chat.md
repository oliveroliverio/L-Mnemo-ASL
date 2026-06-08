#### You said:

L-Mnemo_ASL Now I want to build a Mnemo, but for video, think low bitrate, low frame rate (low enough for efficient processing on local RTX Pro 6000 Blackwell 96gm VRAM, but high enough for accurate sign interpretation a human (and eventually a mLLM) can discern). The app will record low bitrate and low frame rate "always on" recording (after user initializes) and LLM will infer the topic based on surrounding text (around the video), or later infer based on the signs once trained (later). data structure to build for db once the user stops the recording this datastructure is formed TABLE SESSION title: string (hardcoded by user in config.py) unit: string (hardcoded by user in config.py) date created: datetime time created: location: determined by location services (will imlpement later, at the moment, will be hardcoded in config.py) memoryQuadrants: array of memory quadrants if the session lasts longer than 15min. this is the character association of the topic for help with remembering.
#### ChatGPT said:

I’ll map this as a clean “capture layer + session metadata layer” first, then suggest a database schema that won’t block you later when you add sign inference, mLLM annotations, and Memory Quadrants.

Yes — this should be a separate project/repo:

 L-Mnemo_ASL

 Think of it as the **video/sign capture layer** of Mnemo.

 ## Core idea

 Mnemo-ASL records a low-FPS, low-bitrate video session while you study or practice ASL. When the user stops recording, the app creates a Session record with metadata, video file paths, timing, and later LLM/mLLM annotations.

 At first, the app does **not need to understand signs**. It only needs to:

  1. Record efficiently.
 2. Save session metadata.
 3. Attach topic/unit/context.
 4. Map time ranges to Memory Quadrants.
 5. Leave room for future sign recognition.

  ## Suggested first schema

 ### sessions

 SQLCREATE TABLE sessions (
 id INTEGER PRIMARY KEY AUTOINCREMENT,

 title TEXT NOT NULL,
 unit TEXT,
 description TEXT,

 date_created TEXT NOT NULL,
 time_created TEXT NOT NULL,
 started_at TEXT NOT NULL,
 ended_at TEXT,
 duration_seconds INTEGER,

 location_label TEXT,

 video_path TEXT NOT NULL,
 thumbnail_path TEXT,

 fps REAL,
 bitrate_kbps INTEGER,
 resolution_width INTEGER,
 resolution_height INTEGER,

 memory_quadrants_json TEXT,

 llm_topic_guess TEXT,
 llm_summary TEXT,

 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
); For now, memory_quadrants_json can just store something like:

 JSON[
 {
 "quadrant": 20,
 "character": "Barack Obama",
 "start_time": "10:00",
 "end_time": "10:15"
 },
 {
 "quadrant": 21,
 "character": "Bugs Bunny",
 "start_time": "10:15",
 "end_time": "10:30"
 }
] Later, if this becomes important, you can normalize it into its own table.

  ## Better future-proof schema

 Eventually you probably want this:

 SQLsessions
session_videos
session_segments
session_annotations
session_memory_quadrants ### sessions

 High-level study/practice session.

 SQLCREATE TABLE sessions (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 title TEXT NOT NULL,
 unit TEXT,
 date_created TEXT NOT NULL,
 started_at TEXT NOT NULL,
 ended_at TEXT,
 duration_seconds INTEGER,
 location_label TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
); ### session_videos

 Stores actual file info.

 SQLCREATE TABLE session_videos (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 session_id INTEGER NOT NULL,
 video_path TEXT NOT NULL,
 thumbnail_path TEXT,
 fps REAL,
 bitrate_kbps INTEGER,
 resolution_width INTEGER,
 resolution_height INTEGER,
 codec TEXT,
 FOREIGN KEY (session_id) REFERENCES sessions(id)
); ### session_segments

 Useful later for chunking video into 5s, 10s, or 15s inference windows.

 SQLCREATE TABLE session_segments (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 session_id INTEGER NOT NULL,
 start_seconds REAL NOT NULL,
 end_seconds REAL NOT NULL,
 segment_video_path TEXT,
 inferred_topic TEXT,
 transcript_text TEXT,
 notes_markdown TEXT,
 FOREIGN KEY (session_id) REFERENCES sessions(id)
); ### session_memory_quadrants

 SQLCREATE TABLE session_memory_quadrants (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 session_id INTEGER NOT NULL,
 quadrant_number INTEGER NOT NULL,
 character_name TEXT NOT NULL,
 start_time TEXT NOT NULL,
 end_time TEXT NOT NULL,
 FOREIGN KEY (session_id) REFERENCES sessions(id)
);  ## Recommended MVP data model

 Start simple:

 Python@dataclass
class SessionConfig:
 title: str
 unit: str
 location_label: str
 fps: float = 4.0
 bitrate_kbps: int = 350
 width: int = 854
 height: int = 480 For ASL, I’d start with:

 Pythonfps = 6
resolution = 854x480 or 960x540
bitrate = 500–900 kbps That should be low enough for storage and processing, but still human-readable for signs.

  ## First repo structure

 L-Mnemo_ASL/
 config.py
 main.py
 mnemo_asl/
 capture.py
 database.py
 models.py
 memory_quadrants.py
 paths.py
 session.py
 data/
 videos/
 thumbnails/
 mnemo_asl.sqlite  ## MVP flow

 User starts app
→ App reads config.py
→ Starts low-FPS video recording
→ User stops recording
→ App saves video file
→ App calculates duration
→ App calculates Memory Quadrants crossed
→ App creates session row in SQLite
→ App optionally creates thumbnail Later:

 Video chunks
→ mLLM/frame sampler
→ infer signs/topic
→ generate ASL notes
→ attach markdown to session_segments  ## Important design choice

 Do **not** make the first version depend on LLM inference.

 Build this first as a reliable recorder + metadata/session database.

 Then add inference as a separate pipeline:

 capture now
infer later That keeps Mnemo-ASL robust and prevents the app from breaking just because the model, prompt, or GPU pipeline changes.

ChatGPT can make mistakes. Check important info.
