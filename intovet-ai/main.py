"""
인투벳 AI 자동화 파이프라인
사용법: python main.py
"""
import asyncio
import pandas as pd

from agent import create_agent, launch_intovet, check_accessibility, run_agent_task
from extractor import extract_data, save_to_excel, save_dataframe
from generator import generate_analysis, generate_summary


# ── 여기를 원하는 작업에 맞게 수정 ──────────────────────────────────────────

EXTRACT_QUERY = (
    "인투벳 메인 화면에서 환자 목록으로 이동해줘. "
    "이번 달 진료 기록이 있는 환자의 "
    "날짜, 환자명, 보호자명, 진단명, 처방 내용, 진료비를 모두 읽어줘."
)

GENERATE_INSTRUCTION = (
    "위 데이터를 기반으로:\n"
    "1. 날짜별 일 매출 합계\n"
    "2. 진단명별 건수와 평균 진료비\n"
    "3. 처방 빈도 TOP 10\n"
    "세 가지 분석 결과를 각각 별도 섹션으로 CSV에 담아줘."
)

# ────────────────────────────────────────────────────────────────────────────


async def run_pipeline():
    print("=" * 60)
    print(" 인투벳 AI 자동화 파이프라인 시작")
    print("=" * 60)

    # 1. 인투벳 실행 확인
    launch_intovet()

    # 2. 접근성 트리 확인 (처음 한 번만)
    backend = check_accessibility()
    if backend is None:
        print(
            "\n⚠️  UIAutomation 미지원 확인됨.\n"
            "Computer Use API 방식으로 전환하려면 computer_use_main.py를 사용하세요."
        )
        return

    # 3. 에이전트 생성
    agent = create_agent()

    # 4. 데이터 추출
    print("\n[1단계] 인투벳에서 데이터 추출 중...")
    data = await extract_data(agent, EXTRACT_QUERY)

    if not data:
        print("추출된 데이터가 없습니다. EXTRACT_QUERY를 확인하세요.")
        return

    raw_path = save_to_excel(data, "raw_data.xlsx")
    df_raw = pd.DataFrame(data)

    # 5. 데이터 가공/분석
    print("\n[2단계] Claude로 데이터 분석 중...")
    df_result = generate_analysis(df_raw, GENERATE_INSTRUCTION)
    result_path = save_dataframe(df_result, "result.xlsx")

    # 6. 요약 출력
    print("\n[3단계] 요약 생성 중...")
    summary = generate_summary(df_raw)
    print("\n─── 분석 요약 ───")
    print(summary)
    print("─────────────────")

    print(f"\n✅ 완료")
    print(f"   원본 데이터: {raw_path}")
    print(f"   분석 결과:   {result_path}")


if __name__ == "__main__":
    asyncio.run(run_pipeline())
