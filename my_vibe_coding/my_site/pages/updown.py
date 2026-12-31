
import streamlit as st
import random
import sqlite3
import html
from datetime import datetime

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="NUMBER CHALLENGE",
    page_icon="🎯",
    layout="wide"
)

DB_NAME = "number_challenge.db"

LEVELS = {
    "EASY": {"max": 50, "chance": 8},
    "NORMAL": {"max": 100, "chance": 7},
    "HARD": {"max": 500, "chance": 9},
    "SUPER HARD": {"max": 1000, "chance": 10}
}

PLAYER_ICONS = {
    "거미": "🕷️",
    "사람": "🧑",
    "외계인": "👽",
    "로봇": "🤖",
    "유령": "👻",
    "고양이": "🐱",
    "몬스터": "👾",
    "여우": "🦊",
    "공룡": "🦖",
    "토끼": "🐰",
    "상어": "🦈",
    "우주인": "🧑‍🚀"
}


# ==========================================
# 2. 데이터베이스
# ==========================================

def get_connection():
    return sqlite3.connect(DB_NAME)


def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nickname TEXT NOT NULL,
            player_icon TEXT DEFAULT '👽',
            level TEXT NOT NULL,
            attempts INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()

    cursor.execute("PRAGMA table_info(scores)")
    columns = [column[1] for column in cursor.fetchall()]

    if "player_icon" not in columns:
        cursor.execute("""
            ALTER TABLE scores
            ADD COLUMN player_icon TEXT DEFAULT '👽'
        """)

    conn.commit()
    conn.close()


def save_score(nickname, player_icon, level, attempts):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scores
        (nickname, player_icon, level, attempts, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        nickname,
        player_icon,
        level,
        attempts,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()


def get_ranking(level):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT nickname, player_icon, MIN(attempts) AS best
        FROM scores
        WHERE level = ?
        GROUP BY nickname
        ORDER BY best ASC, nickname ASC
        LIMIT 10
    """, (level,))

    result = cursor.fetchall()
    conn.close()

    return result


def get_my_history(nickname):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT level, attempts, created_at
        FROM scores
        WHERE nickname = ?
        ORDER BY id DESC
        LIMIT 20
    """, (nickname,))

    result = cursor.fetchall()
    conn.close()

    return result


def get_my_best(nickname, level):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT MIN(attempts)
        FROM scores
        WHERE nickname = ? AND level = ?
    """, (nickname, level))

    result = cursor.fetchone()[0]
    conn.close()

    return result


create_database()


# ==========================================
# 3. 세션 상태
# ==========================================

defaults = {
    "nickname": "PLAYER",
    "player_icon": "👽",
    "level": "NORMAL",
    "answer": random.randint(1, 100),
    "count": 0,
    "history": [],
    "finished": False,
    "won": False,
    "last_result": "",
    "game_id": 0,
    "score_saved": False,
    "celebrated": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def new_game(level=None):

    if level is None:
        level = st.session_state.level

    st.session_state.level = level

    setting = LEVELS[level]

    st.session_state.answer = random.randint(
        1, setting["max"]
    )

    st.session_state.count = 0
    st.session_state.history = []
    st.session_state.finished = False
    st.session_state.won = False
    st.session_state.last_result = ""
    st.session_state.score_saved = False
    st.session_state.celebrated = False
    st.session_state.game_id += 1


# ==========================================
# 4. 디자인 CSS
# ==========================================

st.markdown("""
<style>

/* 전체 배경 */
.stApp {
    background-color: #101827;
    color: #FFFFFF;
}

header[data-testid="stHeader"] {
    background-color: #101827;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1550px;
}

/* 메인 제목 */
.main-title {
    color: #B8F36B !important;
    font-size: 42px;
    font-weight: 1000;
    letter-spacing: 2px;
    text-align: center;
}

.sub-title {
    color: #AAB6C8 !important;
    font-size: 15px;
    font-weight: bold;
    letter-spacing: 1px;
    text-align: center;
}

/* 공통 패널 */
.panel {
    background-color: #1D293A;
    border: 1px solid #34445B;
    border-radius: 17px;
    padding: 18px;
    margin-bottom: 14px;
    color: #FFFFFF;
}

/* 프로필 전용 밝은 카드 */
.profile-card {
    background: linear-gradient(145deg, #E9F0FF, #DCE7F8);
    border-radius: 16px;
    padding: 20px 12px;
    text-align: center;
    margin: 12px 0;
    border: 1px solid #FFFFFF;
}

.profile-card * {
    color: #101827 !important;
}

.profile-avatar {
    font-size: 65px;
    margin-bottom: 5px;
}

.profile-name {
    font-size: 27px;
    font-weight: 1000;
    margin: 5px 0;
}

.profile-caption {
    font-size: 12px;
    font-weight: bold;
    color: #53627A !important;
}

/* 통계 카드 */
.stat-card {
    background-color: #1D293A;
    border: 1px solid #34445B;
    border-radius: 16px;
    padding: 15px 8px;
    text-align: center;
    min-height: 105px;
}

.stat-number {
    color: #B8F36B !important;
    font-size: 34px;
    font-weight: 1000;
}

.stat-label {
    color: #C1CCDC !important;
    font-size: 13px;
    font-weight: bold;
}

/* 랭킹 */
.rank-item {
    background-color: #26364A;
    border: 1px solid #34445B;
    border-radius: 10px;
    padding: 10px;
    margin: 7px 0;
    color: #FFFFFF !important;
    font-size: 14px;
}

.rank-item * {
    color: #FFFFFF !important;
}

/* 게임 기록 */
.history-item {
    background-color: #26364A;
    border: 1px solid #34445B;
    border-radius: 12px;
    padding: 12px;
    margin: 8px 0;
    color: #FFFFFF !important;
}

.history-item * {
    color: #FFFFFF !important;
}

/* 게임 설명 카드 */
.game-info {
    background: linear-gradient(120deg, #1D293A, #293F52);
    border: 2px solid #B8F36B;
    border-radius: 18px;
    padding: 20px;
    text-align: center;
    margin: 15px 0;
}

.game-info h2 {
    color: #B8F36B !important;
    font-size: 27px;
    margin: 0;
}

.game-info p {
    color: #E0E8F2 !important;
    margin: 5px 0 0 0;
}

/* 결과 카드 */
.result-card {
    background-color: #26364A;
    border: 2px solid #B8F36B;
    border-radius: 16px;
    padding: 17px;
    text-align: center;
    color: #D9FFAA !important;
    font-size: 20px;
    font-weight: 900;
    margin: 15px 0;
}

.result-card * {
    color: #D9FFAA !important;
}

/* 입력창 */
div[data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #101827 !important;
    -webkit-text-fill-color: #101827 !important;
    border: 2px solid #AAB9D0 !important;
    border-radius: 12px !important;
    font-size: 23px !important;
    font-weight: 900 !important;
    min-height: 55px;
}

/* 숫자 입력창 라벨 */
div[data-testid="stNumberInput"] label {
    color: #FFFFFF !important;
}

/* 닉네임 입력 */
section[data-testid="stSidebar"] input {
    background-color: #FFFFFF !important;
    color: #101827 !important;
    -webkit-text-fill-color: #101827 !important;
    border: 1px solid #B8C6DA !important;
}

/* 선택창 */
div[data-testid="stSelectbox"] label {
    color: #FFFFFF !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background-color: #FFFFFF !important;
    border: 1px solid #B8C6DA !important;
    border-radius: 10px !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] * {
    color: #101827 !important;
    -webkit-text-fill-color: #101827 !important;
}

/* 드롭다운 목록 */
div[data-baseweb="popover"],
div[data-baseweb="popover"] *,
ul[role="listbox"] *,
li[role="option"] {
    color: #101827 !important;
    -webkit-text-fill-color: #101827 !important;
}

/* 버튼 */
.stButton > button {
    background-color: #B8F36B !important;
    color: #101827 !important;
    border: 2px solid #B8F36B !important;
    border-radius: 12px !important;
    font-weight: 1000 !important;
    width: 100%;
    min-height: 46px;
}

.stButton > button p,
.stButton > button span {
    color: #101827 !important;
    font-weight: 1000 !important;
}

.stButton > button:hover {
    background-color: #D0FF91 !important;
    border-color: #D0FF91 !important;
}

/* 진행 바 */
div[data-testid="stProgressBar"] > div > div {
    background-color: #B8F36B !important;
}

/* 사이드바 */
section[data-testid="stSidebar"] {
    background-color: #151F30;
    border-right: 1px solid #34445B;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span {
    color: #FFFFFF !important;
}

/* 사이드바 프로필 카드만 검정 글씨 */
section[data-testid="stSidebar"] .profile-card * {
    color: #101827 !important;
}

/* 사이드바 구분선 */
hr {
    border-color: #34445B;
}

/* 대화창 */
div[data-testid="stDialog"] {
    background-color: #1D293A;
    color: #FFFFFF;
}

div[data-testid="stDialog"] h1,
div[data-testid="stDialog"] h2,
div[data-testid="stDialog"] h3,
div[data-testid="stDialog"] p,
div[data-testid="stDialog"] label {
    color: #FFFFFF !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 5. 왼쪽 사이드바 - 프로필
# ==========================================

with st.sidebar:

    st.markdown("""
    <h2 style="color:#B8F36B;">
        👤 PLAYER PROFILE
    </h2>
    <p style="color:#AAB6C8;">
        나만의 게임 캐릭터 만들기
    </p>
    """, unsafe_allow_html=True)

    icon_names = list(PLAYER_ICONS.keys())
    icon_values = list(PLAYER_ICONS.values())

    current_index = (
        icon_values.index(st.session_state.player_icon)
        if st.session_state.player_icon in icon_values
        else 0
    )

    selected_icon_name = st.selectbox(
        "캐릭터 선택",
        icon_names,
        index=current_index,
        format_func=lambda x: (
            PLAYER_ICONS[x] + "  " + x
        ),
        key="profile_icon_select"
    )

    st.session_state.player_icon = PLAYER_ICONS[
        selected_icon_name
    ]

    nickname = st.text_input(
        "나의 닉네임",
        value=st.session_state.nickname,
        max_chars=15,
        key="profile_nickname"
    )

    if nickname.strip():
        st.session_state.nickname = nickname.strip()

    safe_nickname = html.escape(
        st.session_state.nickname
    )

    st.markdown(
        f"""
        <div class="profile-card">
            <div class="profile-avatar">
                {st.session_state.player_icon}
            </div>
            <div class="profile-name">
                {safe_nickname}
            </div>
            <div class="profile-caption">
                NUMBER CHALLENGE PLAYER
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        "<h2 style='color:#B8F36B;'>🏆 LEADERBOARD</h2>",
        unsafe_allow_html=True
    )

    st.caption("NUMBER CHALLENGE RANKING")

    ranking_level = st.selectbox(
        "랭킹 난이도",
        list(LEVELS.keys()),
        index=list(LEVELS.keys()).index(
            st.session_state.level
        ),
        key="ranking_level"
    )

    ranking = get_ranking(ranking_level)

    if ranking:

        for i, (name, icon, score) in enumerate(
            ranking, start=1
        ):

            medal = {
                1: "🥇",
                2: "🥈",
                3: "🥉"
            }.get(i, str(i))

            safe_name = html.escape(name)

            st.markdown(
                f"""
                <div class="rank-item">
                    <b>{medal}　{icon}　{safe_name}</b>
                    <span style="float:right;color:#B8F36B !important;">
                        {score}회
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        st.info("아직 등록된 기록이 없습니다.")

    st.divider()

    @st.dialog("🏆 전체 랭킹")

    def show_full_ranking():

        popup_level = st.selectbox(
            "난이도 선택",
            list(LEVELS.keys()),
            key="popup_level"
        )

        full_ranking = get_ranking(popup_level)

        st.markdown(f"### {popup_level} TOP 10")

        if full_ranking:

            for i, (name, icon, score) in enumerate(
                full_ranking, start=1
            ):

                medal = {
                    1: "🥇",
                    2: "🥈",
                    3: "🥉"
                }.get(i, f"{i}위")

                safe_name = html.escape(name)

                st.markdown(
                    f"""
                    <div class="rank-item">
                        {medal}　{icon}　<b>{safe_name}</b>
                        <span style="float:right;color:#B8F36B !important;">
                            {score}회
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.info("아직 기록이 없습니다.")

    if st.button("전체 랭킹 보기 ↗"):
        show_full_ranking()


# ==========================================
# 6. 메인 제목
# ==========================================

st.markdown(
    '<div class="main-title">NUMBER CHALLENGE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">GUESS THE NUMBER · TEST YOUR SENSE</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# 7. 화면 3단 구성
# ==========================================

game_col, history_col = st.columns(
    [2.3, 0.9],
    gap="medium"
)


# ==========================================
# 8. 가운데 게임 화면
# ==========================================

with game_col:

    st.markdown(
        "### 🎮 GAME MODE"
    )

    selected_level = st.selectbox(
        "난이도를 선택하세요",
        list(LEVELS.keys()),
        index=list(LEVELS.keys()).index(
            st.session_state.level
        ),
        key="game_level"
    )

    if selected_level != st.session_state.level:
        new_game(selected_level)
        st.rerun()

    setting = LEVELS[st.session_state.level]

    max_chance = setting["chance"]
    remaining = max_chance - st.session_state.count

    # 통계 카드
    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-label">🎯 MAX NUMBER</div>
                <div class="stat-number">{setting["max"]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-label">❤️ LIVES LEFT</div>
                <div class="stat-number">{remaining}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        best = get_my_best(
            st.session_state.nickname,
            st.session_state.level
        )

        best_text = (
            str(best) if best is not None else "-"
        )

        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-label">👑 MY BEST</div>
                <div class="stat-number">{best_text}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # 남은 하트
    st.markdown("### ❤️ YOUR LIVES")

    hearts = (
        "❤️ " * remaining
        + "🖤 " * (max_chance - remaining)
    )

    st.markdown(
        f"""
        <div style="
            font-size:27px;
            text-align:center;
            padding:10px;
        ">
            {hearts}
        </div>
        """,
        unsafe_allow_html=True
    )

    # 진행률
    st.markdown("### YOUR PROGRESS")

    st.progress(
        st.session_state.count / max_chance
    )

    st.caption(
        f"CHALLENGE {st.session_state.count} / {max_chance}"
    )

    # 게임 설명
    st.markdown("""
    <div class="game-info">
        <h2>🎲 GUESS THE NUMBER</h2>
        <p>숫자를 입력하고 정답을 맞혀보세요!</p>
    </div>
    """, unsafe_allow_html=True)

    # 숫자 입력
    guess = st.number_input(
        "숫자 입력",
        min_value=1,
        max_value=setting["max"],
        step=1,
        key=f"guess_{st.session_state.game_id}",
        disabled=st.session_state.finished
    )

    # 정답 확인
    if st.button(
        "CHECK ANSWER  →",
        disabled=st.session_state.finished
    ):

        st.session_state.count += 1

        if guess == st.session_state.answer:

            st.session_state.last_result = "CORRECT"
            st.session_state.finished = True
            st.session_state.won = True

            if not st.session_state.score_saved:

                save_score(
                    st.session_state.nickname,
                    st.session_state.player_icon,
                    st.session_state.level,
                    st.session_state.count
                )

                st.session_state.score_saved = True

        elif guess < st.session_state.answer:

            st.session_state.last_result = "UP"

        else:

            st.session_state.last_result = "DOWN"

        st.session_state.history.append({
            "number": int(guess),
            "result": st.session_state.last_result
        })

        if (
            st.session_state.count >= max_chance
            and not st.session_state.won
        ):
            st.session_state.finished = True

        st.rerun()

    # 결과 표시
    if st.session_state.last_result == "UP":

        st.markdown("""
        <div class="result-card">
            ⬆️ UP!<br>
            더 큰 숫자를 입력해 보세요.
        </div>
        """, unsafe_allow_html=True)

    elif st.session_state.last_result == "DOWN":

        st.markdown("""
        <div class="result-card">
            ⬇️ DOWN!<br>
            더 작은 숫자를 입력해 보세요.
        </div>
        """, unsafe_allow_html=True)

    elif st.session_state.last_result == "CORRECT":

        st.markdown("""
        <div class="result-card">
            🎉 CORRECT!<br>
            정답입니다! 정말 잘했어요.
        </div>
        """, unsafe_allow_html=True)

        if not st.session_state.celebrated:
            st.balloons()
            st.session_state.celebrated = True

    # 게임 종료
    if st.session_state.finished:

        if st.session_state.won:

            st.success(
                f"{st.session_state.count}번 만에 정답을 맞혔습니다!"
            )

        else:

            st.error(
                f"기회를 모두 사용했어요. "
                f"정답은 {st.session_state.answer}입니다."
            )

        if st.button("↻ NEW GAME"):

            new_game()
            st.rerun()


# ==========================================
# 9. 오른쪽 MY SCORE
# ==========================================

with history_col:

    st.markdown("### 📊 MY SCORE")

    safe_nickname = html.escape(
        st.session_state.nickname
    )

    st.markdown(
        f"""
        <div class="profile-card">
            <div class="profile-avatar">
                {st.session_state.player_icon}
            </div>
            <div class="profile-caption">
                PLAYER
            </div>
            <div class="profile-name">
                {safe_nickname}
            </div>
            <div class="profile-caption">
                MY GAME HISTORY
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 내 게임 기록
    my_history = get_my_history(
        st.session_state.nickname
    )

    if my_history:

        for level, attempts, date in my_history:

            st.markdown(
                f"""
                <div class="history-item">
                    <b style="color:#B8F36B !important;">
                        {level}
                    </b>
                    <span style="float:right;font-size:12px;">
                        {date}
                    </span>
                    <br>
                    성공 횟수: {attempts}회
                </div>
                """,
                unsafe_allow_html=True
            )

    else:

        st.info("아직 저장된 스코어가 없습니다.")

    st.divider()

    st.markdown("### 🏆 MY BEST RECORD")

    for level in LEVELS:

        best = get_my_best(
            st.session_state.nickname,
            level
        )

        best_text = (
            f"{best}회" if best is not None else "-"
        )

        st.markdown(
            f"""
            <div class="history-item">
                <b>{level}</b>
                <span style="float:right;color:#B8F36B !important;">
                    {best_text}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================================
# 10. 하단
# ==========================================

st.write("")
st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#8292AA;
    font-size:13px;
    font-weight:bold;
    letter-spacing:2px;
    padding:10px;
">
    ✦　NUMBER CHALLENGE · KEEP TRYING　✦
</div>
""", unsafe_allow_html=True)
