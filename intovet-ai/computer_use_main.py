"""
Computer Use API 폴백 버전
UIAutomation이 지원되지 않을 때 사용.
스크린샷 기반으로 인투벳을 제어합니다.
"""
import asyncio
import base64
import io
import json
import time
import pandas as pd
from anthropic import Anthropic
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, OUTPUT_DIR
from extractor import save_to_excel, save_dataframe
from generator import generate_analysis, generate_summary

try:
    from PIL import ImageGrab
    import pyautogui
    CONTROL_AVAILABLE = True
except ImportError:
    CONTROL_AVAILABLE = False
    print("pip install pillow pyautogui 가 필요합니다.")


def capture_screen() -> str:
    """현재 화면을 캡처해 base64로 인코딩."""
    img = ImageGrab.grab()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def execute_action(action: dict):
    """Claude가 지시한 액션을 실행."""
    atype = action.get("type")
    if atype == "screenshot":
        return  # 다음 루프에서 자동 캡처

    elif atype == "mouse_move":
        pyautogui.moveTo(action["x"], action["y"], duration=0.3)

    elif atype == "left_click":
        pyautogui.click(action["x"], action["y"])
        time.sleep(0.5)

    elif atype == "double_click":
        pyautogui.doubleClick(action["x"], action["y"])
        time.sleep(0.5)

    elif atype == "type":
        pyautogui.write(action["text"], interval=0.05)

    elif atype == "key":
        pyautogui.press(action["key"])
        time.sleep(0.3)

    elif atype == "scroll":
        pyautogui.scroll(action.get("delta_y", -3), x=action["x"], y=action["y"])


async def run_computer_use(task: str, max_steps: int = 30) -> str:
    """
    Computer Use API 루프:
    화면 캡처 → Claude 판단 → 액션 실행 → 반복
    """
    if not CONTROL_AVAILABLE:
        raise RuntimeError("pillow, pyautogui 패키지를 설치하세요.")

    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    messages = [{"role": "user", "content": task}]

    for step in range(max_steps):
        screenshot_b64 = capture_screen()

        # 현재 화면을 메시지에 추가
        if step > 0:
            messages.append({
                "role": "user",
                "content": [{
                    "type": "tool_result",
                    "tool_use_id": last_tool_id,
                    "content": [{
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": screenshot_b64,
                        },
                    }],
                }],
            })

        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=4096,
            tools=[{
                "type": "computer_use_20250124",
                "name": "computer",
                "display_width_px": 1920,
                "display_height_px": 1080,
            }],
            messages=messages,
            betas=["computer-use-2025-01-24"],
        )

        messages.append({"role": "assistant", "content": response.content})

        # 완료 또는 텍스트 응답 시 종료
        if response.stop_reason == "end_turn":
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            return "완료"

        # 도구 사용 처리
        last_tool_id = None
        for block in response.content:
            if block.type == "tool_use":
                last_tool_id = block.id
                action = block.input
                print(f"  [{step+1}] 액션: {action.get('action', action)}")
                execute_action(action)
                time.sleep(0.8)

        if last_tool_id is None:
            break

    return "최대 스텝 도달"


async def run_pipeline_computer_use():
    print("=" * 60)
    print(" 인투벳 AI 자동화 (Computer Use API 방식)")
    print("=" * 60)

    # 1. 인투벳 탐색 및 데이터 추출
    print("\n[1단계] 인투벳에서 데이터 추출 중...")
    raw_text = await run_computer_use(
        "인투벳 프로그램 창으로 이동해서 환자 목록 화면을 열어줘. "
        "이번 달 진료 기록의 날짜, 환자명, 진단명, 진료비를 모두 찾아서 "
        "JSON 배열 형식으로 화면에 표시해줘."
    )

    # 응답에서 JSON 파싱
    import re
    match = re.search(r'\[.*\]', raw_text, re.DOTALL)
    if not match:
        print("데이터 추출 실패. 응답:", raw_text[:300])
        return

    import json
    data = json.loads(match.group())
    df_raw = pd.DataFrame(data)
    save_to_excel(data, "raw_data.xlsx")

    # 2. 데이터 가공
    print("\n[2단계] 데이터 분석 중...")
    df_result = generate_analysis(
        df_raw,
        "날짜별 매출 합계, 진단명별 건수와 평균 진료비를 분석해줘."
    )
    save_dataframe(df_result, "result.xlsx")

    print("\n✅ 완료")


if __name__ == "__main__":
    asyncio.run(run_pipeline_computer_use())
