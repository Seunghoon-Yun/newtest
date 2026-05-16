import json
import re
import os
import pandas as pd
from config import OUTPUT_DIR


def parse_json_from_response(text: str) -> list[dict]:
    """Claude 응답 텍스트에서 JSON 배열을 추출."""
    match = re.search(r'\[.*?\]', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # 마크다운 코드블록 안의 JSON 시도
    match = re.search(r'```(?:json)?\s*(\[.*?\])\s*```', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    print("⚠️  JSON 파싱 실패. 원본 텍스트 반환.")
    return []


async def extract_data(agent, query: str) -> list[dict]:
    """
    인투벳에서 특정 데이터를 추출하여 딕셔너리 리스트로 반환.

    Args:
        agent: Windows-Use 에이전트 인스턴스
        query: 추출할 데이터 설명 (자연어)

    Returns:
        추출된 데이터의 딕셔너리 리스트
    """
    prompt = (
        f"{query}\n\n"
        "추출한 데이터를 반드시 아래 형식의 JSON 배열로 반환해줘:\n"
        '[{"컬럼1": "값1", "컬럼2": "값2"}, ...]\n'
        "JSON 외의 설명은 필요 없어."
    )
    raw = await agent.run(prompt)
    data = parse_json_from_response(raw)

    if not data:
        print("데이터 추출 결과 없음. 에이전트 응답:")
        print(raw[:500])

    return data


def save_to_excel(data: list[dict], filename: str) -> str:
    """데이터를 Excel 파일로 저장하고 경로 반환."""
    if not data:
        print("저장할 데이터가 없습니다.")
        return ""

    path = os.path.join(OUTPUT_DIR, filename)
    df = pd.DataFrame(data)
    df.to_excel(path, index=False, engine="openpyxl")
    print(f"저장 완료: {path}  ({len(df)}행)")
    return path


def save_dataframe(df: pd.DataFrame, filename: str) -> str:
    """DataFrame을 Excel 파일로 저장하고 경로 반환."""
    path = os.path.join(OUTPUT_DIR, filename)
    df.to_excel(path, index=False, engine="openpyxl")
    print(f"저장 완료: {path}  ({len(df)}행)")
    return path
