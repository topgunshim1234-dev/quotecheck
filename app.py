import streamlit as st
import difflib
import json

# ==========================================
# 1. 가상의 원문 데이터베이스 (DB) 구성
# [대학 글쓰기] 및 아주대 학생들이 자주 쓰는 지정 도서/텍스트 예시
# ==========================================
ORIGINAL_BOOKS_DB = {
    "두근두근 내 인생 (김애란)": {
        "author": "김애란",
        "texts": {
            "42": "아버지가 어머니를 향해 가졌던 마음은 아마도 눈이 멀어버릴 것 같은 눈부심이었을 것이다.",
            "105": "가장 눈부신 순간에 가장 깊은 어둠을 마주하는 것이 인간의 운명일지도 모른다."
        }
    },
    "칼의 노래 (김훈)": {
        "author": "김훈",
        "texts": {
            "12": "버려진 섬마다 꽃이 피었다. 꽃이 피는 전선은 아득하고 아팠다.",
            "88": "죽음은 가볍지 않았다. 그러나 내게는 삶이 더 무거웠다."
        }
    },
    "정의란 무엇인가 (마이클 샌델)": {
        "author": "마이클 샌델",
        "texts": {
            "21": "정의로운 사회는 단순히 공리를 극대화하거나 선택의 자유를 확보하는 것만으로는 달성할 수 없다.",
            "145": "공동체의 구성원으로서 우리는 역사적 책임과 도덕적 의무를 공유한다."
        }
    }
}

# ==========================================
# 2. 핵심 로직: 인용구 비교 및 분석 함수
# ==========================================
def analyze_quote(selected_book, page_num, user_quote):
    # DB에서 해당 책과 페이지의 원문 가져오기
    book_info = ORIGINAL_BOOKS_DB.get(selected_book)
    if not book_info or page_num not in book_info["texts"]:
        return None, "선택하신 도서 및 페이지의 원문 데이터를 찾을 수 없습니다. (프로토타입용 DB 확인 요망)"
    
    origin_text = book_info["texts"][page_num]
    
    # 텍스트 유사도 계산 (difflib 활용)
    matcher = difflib.SequenceMatcher(None, origin_text.replace(" ", ""), user_quote.replace(" ", ""))
    similarity_score = int(matcher.ratio() * 100)
    
    # 신호등 상태 및 색상 정의
    if similarity_score >= 90:
        status = "안전"
        color = "green"
        feedback = "원문과 일치율이 매우 높습니다! 인용 형식이 올바르며, 저자의 의도를 정확하게 전달하고 있습니다."
    elif similarity_score >= 60:
        status = "주의"
        color = "orange"
        feedback = "원문과 일부 다른 단어나 조사가 발견되었습니다. 오타나 누락이 없는지 원문을 다시 확인하고 직접 인용 부호(\"\")를 올바르게 사용했는지 체크하세요."
    else:
        status = "위험"
        color = "red"
        feedback = "원문과 일치율이 너무 낮거나, 페이지 정보가 잘못되었습니다. 인용구를 자의적으로 왜곡했거나 출처 오류일 가능성이 높으니 반드시 원본 서적을 재확인하십시오."
        
    # 글자 차이점 하이라이팅 생성 (단어 단위 비교)
    diff_html = ""
    origin_words = origin_text.split()
    user_words = user_quote.split()
    
    # 간단한 시각적 비교를 위한 하이라이팅 처리
    for word in user_words:
        if word in origin_text:
            diff_html += f"<span>{word} </span>"
        else:
            diff_html += f"<span style='background-color: #ffcccc; color: #cc0000; font-weight: bold; text-decoration: underline;'>{word}</span> "

    return {
        "score": similarity_score,
        "status": status,
        "color": color,
        "origin_text": origin_text,
        "feedback": feedback,
        "highlighted_html": diff_html
    }, None

# ==========================================
# 3. Streamlit UI 화면 레이아웃 설계
# ==========================================
def main():
    st.set_page_config(page_title="QuoteCheck - 미디어 리터러시 교육 시스템", page_icon="📱", layout="centered")
    
    # 상단 헤더
    st.title("📱 QuoteCheck")
    st.caption("아주대학교 [대학 글쓰기] 과목 전용 AI 기반 인용구 신뢰도 판단 시스템")
    st.markdown("---")
    
    # 사이드바 - 학생 정보 및 대시보드
    st.sidebar.header("🎓 학생 프로필")
    st.sidebar.text("이름: 심호준 (학생)")
    st.sidebar.text("소속: 국방디지털융합학과")
    st.sidebar.text("수강 과목: 대학 글쓰기 (03분반)")
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("💡 미디어 리터러시 가이드")
    st.sidebar.info(
        "**올바른 인용의 3원칙**\n"
        "1. **정확성:** 저자의 글자, 조사 하나 바꾸지 않고 그대로 가져오기\n"
        "2. **출처 표기:** 도서명, 저자, 발행연도, 페이지 필수 기재\n"
        "3. **맥락 유지:** 문맥을 왜곡하여 내 주장에 맞게 짜맞추지 않기"
    )

    # 메인 화면 탭 구성
    tab1, tab2 = st.tabs(["📝 인용구 신뢰도 검증", "📊 나의 학습 오답노트"])
    
    with tab1:
        st.subheader("🔍 과제 인용구 검사하기")
        st.write("작성 중인 에세이에 포함된 인용구 정보를 입력해 주세요.")
        
        # 폼 레이아웃
        col1, col2 = st.columns(2)
        with col1:
            selected_book = st.selectbox("📚 대상 도서 선택", list(ORIGINAL_BOOKS_DB.keys()))
        with col2:
            page_num = st.selectbox("📄 페이지 번호", ["12", "21", "42", "88", "105", "145"])
            
        user_quote = st.text_area(
            "✍️ 학생이 작성한 인용구 입력", 
            placeholder="책에 적힌 문장을 그대로 입력하거나 인용 수정한 문장을 입력하세요.",
            height=100
        )
        
        # 분석 버튼 클릭 시
        if st.button("🚀 AI 인용 신뢰도 분석 시작"):
            if not user_quote.strip():
                st.warning("분석할 인용구 내용을 입력해 주세요.")
            else:
                with st.spinner("AI 엔진이 원문 DB와 비교 분석 중입니다..."):
                    result, error = analyze_quote(selected_book, page_num, user_quote)
                    
                    if error:
                        st.error(error)
                    else:
                        st.markdown("### 📊 분석 결과 리포트")
                        
                        # 신호등 및 점수 시각화 리포트 존
                        score = result["score"]
                        color = result["color"]
                        status = result["status"]
                        
                        # 상단 컬러 밴드 스코어 박스
                        if color == "green":
                            st.success(f"### 🟢 [{status}] 신뢰도 점수: {score}%")
                        elif color == "orange":
                            st.warning(f"### 🟡 [{status}] 신뢰도 점수: {score}%")
                        else:
                            st.error(f"### 🔴 [{status}] 신뢰도 점수: {score}%")
                        
                        # 상세 비교 박스
                        st.markdown("#### 🔍 문장 대조 분석")
                        st.info(f"**📖 도서 원문:**\n\"{result['origin_text']}\"")
                        
                        # 하이라이팅 표시
                        st.markdown("**✍️ 내가 입력한 문장 (의심 요소 시각화):**")
                        st.markdown(f"<div style='padding:10px; border-radius:5px; border:1px solid #ddd; background-color:#f9f9f9;'>{result['highlighted_html']}</div>", unsafe_unsafe_html=True)
                        st.caption("⚠️ 빨간색 밑줄 처리된 부분은 원문과 일치하지 않거나 누락/변형된 의심 요소입니다.")
                        
                        # AI 학습 피드백
                        st.markdown("#### 💡 스스로 학습을 위한 AI 피드백")
                        st.write(result["feedback"])
                        
                        st.markdown("---")
                        st.success("🎯 해당 피드백을 바탕으로 글쓰기 과제를 스스로 수정해 보세요! 비판적 검토 능력이 향상됩니다.")

    with tab2:
        st.subheader("📈 인용 습관 분석 및 오답노트")
        st.write("스스로 정보를 분석하고 판단할 수 있도록 돕는 학습 통계 페이지입니다.")
        
        col1, col2, col3 = st.columns(3)
        col1.metric("총 검사 횟수", "14회")
        col2.metric("🟢 안전 판정", "9회")
        col3.metric("⚠️ 주의/위험 판정", "5회", delta="-2회 개선됨")
        
        st.markdown("#### 🧐 나의 주요 오답 유형")
        st.markdown(
            "- **1위: 조사 및 어미 자의적 변형 (60%)**\n"
            "  * 💡 *조언: 직접 인용을 할 때는 필자의 문체를 그대로 유지해야 합니다.*\n"
            "- **2위: 맥락 왜곡 및 과장 인용 (25%)**\n"
            "- **3위: 단순 타자 오타 (15%)**"
        )

if __name__ == "__main__":
    main()
