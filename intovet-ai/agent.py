import asyncio
import subprocess
import time
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, INTOVET_EXE_PATH, INTOVET_WINDOW_TITLE


def create_agent():
    """Windows-Use 에이전트 생성. 실패 시 pywinauto 폴백 여부 확인."""
    try:
        from windows_use import WindowsUseAgent
        agent = WindowsUseAgent(
            llm_provider="anthropic",
            api_key=ANTHROPIC_API_KEY,
            model=CLAUDE_MODEL,
        )
        print("Windows-Use 에이전트 초기화 완료")
        return agent
    except ImportError:
        raise RuntimeError(
            "windows-use 패키지가 설치되지 않았습니다.\n"
            "pip install windows-use 를 실행하세요."
        )


def launch_intovet():
    """인투벳이 실행 중이 아니면 실행."""
    import pywinauto.findwindows as fw
    try:
        fw.find_windows(title_re=f".*{INTOVET_WINDOW_TITLE}.*")
        print("인투벳 이미 실행 중")
    except Exception:
        print(f"인투벳 실행 중: {INTOVET_EXE_PATH}")
        subprocess.Popen(INTOVET_EXE_PATH)
        time.sleep(5)  # 프로그램 로딩 대기


def check_accessibility():
    """
    인투벳이 UIAutomation을 지원하는지 확인하고 결과를 출력.
    Accessibility Insights 없이 pywinauto로 빠르게 확인.
    """
    from pywinauto.application import Application

    print("\n=== 접근성 트리 확인 ===")
    for backend in ("uia", "win32"):
        try:
            app = Application(backend=backend).connect(
                title_re=f".*{INTOVET_WINDOW_TITLE}.*", timeout=5
            )
            win = app.top_window()
            print(f"[{backend.upper()}] 연결 성공 ✅")
            win.print_control_identifiers(depth=3)
            return backend
        except Exception as e:
            print(f"[{backend.upper()}] 실패: {e}")

    print("⚠️  UIAutomation/Win32 모두 실패 → Computer Use API 방식 필요")
    return None


async def run_agent_task(agent, task: str) -> str:
    """에이전트에게 자연어 태스크를 전달하고 결과 반환."""
    print(f"\n태스크: {task[:80]}{'...' if len(task) > 80 else ''}")
    result = await agent.run(task)
    return result
