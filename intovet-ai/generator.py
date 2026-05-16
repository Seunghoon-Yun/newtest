import io
import pandas as pd
from anthropic import Anthropic
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL


def generate_analysis(df: pd.DataFrame, instruction: str) -> pd.DataFrame:
    """
    추출된 데이터를 기반으로 Claude가 분석/가공 데이터를 생성.

    Args:
        df: 인투벳에서 추출한 원본 DataFrame
        instruction: 가공/분석 지시 (자연어)

    Returns:
        분석 결과 DataFrame
    """
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    csv_text = df.to_csv(index=False, encoding="utf-8-sig")

    prompt = (
        f"다음은 동물병원 EMR에서 추출한 데이터입니다:\n\n"
        f"```csv\n{csv_text}\n```\n\n"
        f"요청: {instruction}\n\n"
        "결과를 CSV 형식으로만 반환해줘. 설명 없이 CSV 데이터만."
    )

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=8096,
        messages=[{"role": "user", "content": prompt}],
    )

    result_text = response.content[0].text.strip()

    # 마크다운 코드블록 제거
    if result_text.startswith("```"):
        result_text = "\n".join(result_text.split("\n")[1:])
    if result_text.endswith("```"):
        result_text = "\n".join(result_text.split("\n")[:-1])

    try:
        return pd.read_csv(io.StringIO(result_text))
    except Exception as e:
        print(f"CSV 파싱 실패: {e}\n원본:\n{result_text[:300]}")
        return pd.DataFrame({"결과": [result_text]})


def generate_summary(df: pd.DataFrame) -> str:
    """데이터의 자연어 요약을 생성."""
    client = Anthropic(api_key=ANTHROPIC_API_KEY)
    csv_text = df.to_csv(index=False, encoding="utf-8-sig")

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=2048,
        messages=[{
            "role": "user",
            "content": (
                f"다음 동물병원 데이터를 한국어로 간결하게 요약해줘:\n\n{csv_text}"
            ),
        }],
    )
    return response.content[0].text
