import os

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "your-api-key-here")
CLAUDE_MODEL = "claude-opus-4-7"

# 인투벳 프로그램 경로 (설치 경로에 맞게 수정)
INTOVET_EXE_PATH = r"C:\Program Files\IntoVet\IntoVet.exe"
INTOVET_WINDOW_TITLE = "인투벳"  # 실제 창 제목으로 수정

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
