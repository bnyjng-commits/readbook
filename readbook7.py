import streamlit as st
import pandas as pd
import datetime


def main():
    st.title("개인 소장용 독서기록장 (CSV)")
    st.write("내 컴퓨터에 파일을 저장(다운로드)하고, 다음에 올 때 다시 불러와서(업로드) 이어 쓰세요!")

    # 1. 파일 업로드 구역 (과거 기록 불러오기)
    st.info("💡 처음 오셨다면 바로 아래에서 기록을 추가하세요. 기존 파일이 있다면 여기에 올려주세요.")
    uploaded_file = st.file_uploader("기존 독서기록 파일(CSV) 업로드", type=["csv"])

    # 데이터를 보관할 임시 금고(데이터프레임) 만들기
    if "df_logs" not in st.session_state:
        # 파일이 없을 때를 대비해 미리 양식(컬럼 제목)을 만들어 둡니다.
        st.session_state.df_logs = pd.DataFrame(columns=["연번", "책 제목", "저자", "완독 날짜", "별점", "메모"])

    # 사용자가 파일을 올렸다면? 그 파일을 읽어서 금고에 넣습니다.
    if uploaded_file is not None:
        try:
            # 업로드된 CSV 읽기
            st.session_state.df_logs = pd.read_csv(uploaded_file)
            st.success("기록을 성공적으로 불러왔습니다!")
        except Exception as e:
            st.error("파일을 읽는 데 문제가 발생했습니다.")

    st.markdown("---")

    # 2. 새로운 기록 입력 구역
    st.subheader("새 기록 추가하기")
    title = st.text_input("책 제목")
    author = st.text_input("저자")
    read_date = st.date_input("완독 날짜", value=datetime.date.today())
    rating = st.selectbox("별점", options=[1, 2, 3, 4, 5])
    memo = st.text_area("한 줄 감상 또는 메모")

    if st.button("기록 추가"):
        if not title.strip() or not author.strip():
            st.error("책 제목과 저자는 필수입니다.")
        else:
            # 새로 입력한 데이터를 1줄짜리 표(데이터프레임)로 만듭니다.
            new_record = pd.DataFrame([{
                "연번": 0,  # 임시 값 (정렬 후 다시 번호를 매길 예정)
                "책 제목": title.strip(),
                "저자": author.strip(),
                "완독 날짜": str(read_date),
                "별점": rating,
                "메모": memo.strip()
            }])

            # 기존 표 아래에 새로운 1줄을 철썩 붙입니다.
            st.session_state.df_logs = pd.concat([st.session_state.df_logs, new_record], ignore_index=True)

            # 날짜를 기준으로 최신순 정렬을 합니다.
            st.session_state.df_logs = st.session_state.df_logs.sort_values(by="완독 날짜", ascending=False).reset_index(
                drop=True)

            # 정렬된 순서대로 '연번'을 1번부터 다시 예쁘게 매겨줍니다.
            st.session_state.df_logs["연번"] = st.session_state.df_logs.index + 1

            st.success("기록이 추가되었습니다. 화면 맨 아래의 [다운로드] 버튼을 꼭 눌러서 저장하세요!")

    # 3. 현재 기록 화면에 보여주기
    st.markdown("---")
    st.subheader("현재 기록 목록")
    # 표 형태로 화면에 깔끔하게 출력해주는 Streamlit 마법 도구입니다.
    st.dataframe(st.session_state.df_logs, use_container_width=True)

    # 4. 내 컴퓨터로 다운로드 (저장하기)
    if not st.session_state.df_logs.empty:
        st.markdown("### 💾 변경된 내용 저장하기")

        # [수정된 부분] 엑셀에서 한글이 깨지지 않도록 'utf-8-sig' 도장을 찍어서 바이트로 변환합니다.
        csv = st.session_state.df_logs.to_csv(index=False).encode('utf-8-sig')

        st.download_button(
            label="📥 내 컴퓨터에 CSV 파일로 저장하기",
            data=csv,
            file_name="my_reading_log.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()