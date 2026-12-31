
import streamlit as st
import random
from urllib.parse import quote

# ----------------------------------
# 1. 기본 페이지 설정
# ----------------------------------
st.set_page_config(
    page_title="오늘 뭐 먹지?",
    page_icon="🍽️",
    layout="centered"
)

# ----------------------------------
# 2. 디자인 CSS
# ----------------------------------
st.markdown("""
<style>
.stApp {
    background-color: #F1F0EA;
}

.main .block-container {
    max-width: 750px;
    padding-top: 3rem;
}

h1, h2, h3, p, label {
    color: #343B35;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    color: #34483C;
    margin-bottom: 5px;
}

.sub-title {
    text-align: center;
    color: #777D73;
    font-size: 15px;
    margin-bottom: 35px;
}

.menu-card {
    background-color: #FFFFFF;
    border-radius: 20px;
    padding: 30px;
    text-align: center;
    margin-top: 20px;
    border: 1px solid #E2E4D9;
}

.menu-name {
    font-size: 36px;
    font-weight: bold;
    color: #34483C;
    margin-top: 10px;
}

.stButton > button {
    width: 100%;
    border-radius: 12px;
    height: 52px;
    background-color: #71866D;
    color: white;
    border: none;
    font-weight: bold;
    font-size: 17px;
}

.stButton > button:hover {
    background-color: #536B53;
    color: white;
}

.map-link {
    display: block;
    background-color: #F4D66D;
    color: #333333 !important;
    text-align: center;
    padding: 15px;
    border-radius: 12px;
    text-decoration: none !important;
    font-weight: bold;
    margin-top: 15px;
}

.map-link:hover {
    background-color: #EBC64B;
}

hr {
    border: 1px solid #DDDED5;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------
# 3. 카테고리별 메뉴 데이터
# ----------------------------------
category_icons = {
    "한식": "🇰🇷",
    "중식": "🇨🇳",
    "일식": "🇯🇵",
    "양식": "🍝",
    "분식": "🍢",
    "아시안": "🌏"
}

default_menus = {
    "한식": [
        "제육볶음", "김치찌개", "된장찌개", "불고기",
        "비빔밥", "순두부찌개", "국밥", "삼겹살",
        "닭갈비", "부대찌개", "칼국수", "쭈꾸미볶음",
        "감자탕", "갈비탕", "찜닭", "육개장",
        "냉면", "보쌈"
    ],
    "중식": [
        "짜장면", "짬뽕", "탕수육", "마라탕",
        "마라샹궈", "볶음밥", "깐풍기", "마파두부",
        "유린기", "울면", "고추잡채", "양장피"
    ],
    "일식": [
        "돈카츠", "초밥", "라멘", "우동",
        "규동", "연어덮밥", "가츠동", "소바",
        "오므라이스", "텐동", "카레라이스",
        "회덮밥", "나베", "야끼소바"
    ],
    "양식": [
        "파스타", "피자", "리조또", "스테이크",
        "햄버거", "샐러드", "토마토파스타",
        "크림파스타", "필라프", "라자냐",
        "샌드위치", "뇨끼", "감바스"
    ],
    "분식": [
        "떡볶이", "김밥", "라볶이", "순대",
        "튀김", "쫄면", "라면", "잔치국수",
        "비빔국수", "참치김밥", "치즈김밥"
    ],
    "아시안": [
        "쌀국수", "팟타이", "분짜", "나시고랭",
        "월남쌈", "반미", "카오팟", "똠얌꿍"
    ]
}

# ----------------------------------
# 4. 사용자 메뉴와 기록 저장
# ----------------------------------
if "menus" not in st.session_state:
    st.session_state.menus = {
        category: items.copy()
        for category, items in default_menus.items()
    }

if "history" not in st.session_state:
    st.session_state.history = []

if "selected_menu" not in st.session_state:
    st.session_state.selected_menu = None

if "selected_category" not in st.session_state:
    st.session_state.selected_category = None

# ----------------------------------
# 5. 앱 제목
# ----------------------------------
st.markdown(
    '<div class="main-title">오늘 뭐 먹지? 🍽️</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">오늘의 고민은 여기서 끝! 메뉴를 골라드릴게요.</div>',
    unsafe_allow_html=True
)

st.divider()

# ----------------------------------
# 6. 지역 입력
# ----------------------------------
st.subheader("📍 주변 맛집 찾기")

area = st.text_input(
    "검색할 지역을 입력해 주세요.",
    placeholder="예: 의정부역, 신한대학교"
)

st.divider()

# ----------------------------------
# 7. 카테고리 선택
# ----------------------------------
st.subheader("🍴 어떤 음식이 먹고 싶나요?")

category_list = list(category_icons.keys())

selected_category = st.selectbox(
    "음식 카테고리",
    options=category_list,
    format_func=lambda x: f"{category_icons[x]}  {x}",
    key="food_category"
)

# 중요:
# 카테고리 선택만으로는 메뉴 추천을 실행하지 않음.

st.divider()

# ----------------------------------
# 8. 메뉴 추천 버튼
# ----------------------------------
st.subheader("🎲 오늘의 메뉴 추천")

if st.button("오늘의 메뉴 뽑기", key="recommend_button"):

    available_menus = st.session_state.menus[selected_category]

    if available_menus:
        result = random.choice(available_menus)

        st.session_state.selected_menu = result
        st.session_state.selected_category = selected_category

        st.session_state.history.insert(0, result)
        st.session_state.history = st.session_state.history[:10]

    else:
        st.warning("이 카테고리에 등록된 메뉴가 없습니다.")

# ----------------------------------
# 9. 추천 결과 표시
# ----------------------------------
if st.session_state.selected_menu:

    result = st.session_state.selected_menu
    result_category = st.session_state.selected_category

    st.markdown(f"""
    <div class="menu-card">
        <div style="font-size: 18px; color: #858B7D;">
            TODAY'S PICK
        </div>
        <div style="font-size: 50px; margin: 12px;">
            {category_icons[result_category]}
        </div>
        <div class="menu-name">
            {result}
        </div>
        <p style="color: #858B7D;">
            오늘은 이 메뉴 어떠세요?
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ----------------------------------
    # 10. 네이버 지도 검색 연결
    # ----------------------------------
    st.markdown("### 🗺️ 주변 맛집 검색")

    if area.strip():

        search_keyword = f"{area.strip()} {result} 맛집"

        naver_map_url = (
            "https://map.naver.com/p/search/"
            + quote(search_keyword)
        )

        st.markdown(
            f'<a class="map-link" href="{naver_map_url}" target="_blank">'
            '🟢 네이버 지도에서 맛집 찾기'
            '</a>',
            unsafe_allow_html=True
        )

        st.caption(
            f"네이버 지도에서 '{search_keyword}' 검색 결과를 확인할 수 있어요."
        )

    else:
        st.info("위쪽에 지역을 입력하면 네이버 지도 검색 버튼이 나타납니다.")

# ----------------------------------
# 11. 나만의 메뉴 추가
# ----------------------------------
st.divider()

st.subheader("➕ 나만의 메뉴 추가")

with st.form("add_menu_form"):

    new_category = st.selectbox(
        "추가할 음식 카테고리",
        category_list,
        format_func=lambda x: f"{category_icons[x]}  {x}",
        key="add_category"
    )

    new_menu = st.text_input(
        "추가할 메뉴 이름",
        placeholder="예: 로제떡볶이"
    )

    submitted = st.form_submit_button("메뉴 추가하기")

    if submitted:

        menu_name = new_menu.strip()

        if not menu_name:
            st.warning("메뉴 이름을 입력해 주세요.")

        elif menu_name in st.session_state.menus[new_category]:
            st.warning("이미 등록된 메뉴입니다.")

        else:
            st.session_state.menus[new_category].append(menu_name)
            st.success(f"'{menu_name}' 메뉴가 추가되었습니다!")
            st.rerun()

# ----------------------------------
# 12. 추천 기록
# ----------------------------------
st.divider()

st.subheader("📋 최근 추천 기록")

if st.session_state.history:

    for index, menu in enumerate(st.session_state.history, 1):
        st.write(f"{index}. 🍽️ {menu}")

else:
    st.caption("아직 추천 기록이 없습니다.")

# ----------------------------------
# 13. 전체 메뉴 확인
# ----------------------------------
st.divider()

st.subheader("📚 카테고리별 전체 메뉴")

for category, menus in st.session_state.menus.items():

    with st.expander(
        f"{category_icons[category]} {category} ({len(menus)}개)"
    ):
        st.write(", ".join(menus))

# ----------------------------------
# 14. 하단 문구
# ----------------------------------
st.divider()

st.markdown(
    "<p style='text-align:center; color:#858B7D;'>"
    "YOUR DAILY FOOD PICK 🍽️"
    "</p>",
    unsafe_allow_html=True
)
