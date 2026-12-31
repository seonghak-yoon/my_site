from datetime import datetime
from pathlib import Path
import streamlit as st

# 페이지 기본 설정
st.set_page_config(page_title="윤성학의 디지털 명함", page_icon="☁️", layout="wide")

# --- 세션 상태 초기화 ---
if "guestbook" not in st.session_state:
  st.session_state.guestbook = [
      {
          "name": "방문자 예시",
          "msg": "첫 웹페이지 만든 거 축하해! 한걸음씩 파이팅🔥",
          "time": "방금 전",
      }
  ]

# 현재 메인(큰 화면)에 보여줄 섹션 상태 (기본값: 'intro')
if "active_section" not in st.session_state:
  st.session_state.active_section = "intro"

# --- 왼쪽 사이드바: 프로필 영역 ---
with st.sidebar:
  profile_png = Path("profile.png")
  profile_jpg = Path("profile.jpg")

  if profile_png.exists():
    st.image(str(profile_png), width=200)
  elif profile_jpg.exists():
    st.image(str(profile_jpg), width=200)
  else:
    # 프로필 사진이 없을 때 깔끔한 원형 이모지 영역
    st.markdown(
        "<div style='font-size: 72px; text-align: center; padding: 20px;"
        " background-color: #D4E6FA; border-radius: 50%; width: 130px;"
        " height: 130px; line-height: 90px; margin: 0 auto 15px"
        " auto;'>🏀</div>",
        unsafe_allow_html=True,
    )

  st.title("윤성학")
  st.caption("한걸음씩 천천히")
  st.divider()
  st.write("**보는 사람:** 친구들")
  st.write("**MBTI:** INFP")
  st.link_button(
      "인스타그램 구경가기",
      "https://www.instagram.com/kahgnus",
      use_container_width=True,
  )
  st.divider()

  if st.button("🎈 성학이 응원하기", use_container_width=True):
    st.balloons()
    st.success("응원 고마워! 힘내서 한걸음씩 가볼게 ☁️")

# --- 본문 상단 헤더 ---
st.header("안녕하세요! 윤성학입니다 👋")
st.write(
    "한성대학교 기업경영트랙 전공하고 있고, 운동하는 것을 좋아하는 윤성학입니다."
)
st.write("")


# --- 각 섹션을 그리는 함수 (크기: is_main이 True면 메인용, False면 오른쪽 미니용) ---
def render_intro(is_main):
  with st.container(border=True):
    if is_main:
      st.subheader("🎬 소개 & 내가 좋아하는 영상")
      # 영상이 너무 커지지 않게 안쪽에서 비율을 한 번 더 나눠서 깔끔한 크기로 표시
      v_col, _ = st.columns([3, 1])
      with v_col:
        st.video("https://youtu.be/ouNTX-W9sIc?si=5snlJSpFMcdKHsUo")
    else:
      st.markdown("**🎬 소개 & 영상**")
      st.caption("내가 좋아하는 유튜브 영상 보기")
      if st.button("크게 보기", key="btn_intro", use_container_width=True):
        st.session_state.active_section = "intro"
        st.rerun()


def render_hobby(is_main):
  with st.container(border=True):
    if is_main:
      st.subheader("🎸 취미 & 오늘의 기분")
      c1, c2 = st.columns(2)
      with c1:
        st.markdown("**나의 취미**")
        st.markdown("- 🎸 **기타**\n- 🏀 **농구**\n- ⚽ **풋살**")
      with c2:
        mood = st.selectbox(
            "오늘 기분은 어때?",
            ["신남 😄", "보통 🙂", "피곤함 🥱", "운동 마려움 🔥"],
            index=1,
        )
        if mood == "신남 😄":
          st.success("오늘 텐션 최고! 이 기분 그대로 즐기자 🎉")
        elif mood == "보통 🙂":
          st.info("평온한 하루도 좋지! 한걸음씩 천천히 가보자 ☁️")
        elif mood == "피곤함 🥱":
          st.warning("오늘 고생 많았어. 푹 쉬고 내일 다시 파이팅!")
        elif mood == "운동 마려움 🔥":
          st.success("농구공이랑 풋살화 챙길 시간! 바로 가보자고!")
    else:
      st.markdown("**🎸 취미 & 오늘의 기분**")
      st.caption("기타, 농구, 풋살 / 기분 체크하기")
      if st.button("크게 보기", key="btn_hobby", use_container_width=True):
        st.session_state.active_section = "hobby"
        st.rerun()


def render_guestbook(is_main):
  with st.container(border=True):
    if is_main:
      st.subheader("📝 한마디 방명록")
      with st.form("guestbook_form", clear_on_submit=True):
        name = st.text_input("이름 (또는 별명)", placeholder="예: 홍길동")
        msg = st.text_area("남길 한마디", placeholder="예: 웹페이지 멋지다!")
        submitted = st.form_submit_button("방명록 남기기")
        if submitted:
          if name.strip() and msg.strip():
            now = datetime.now().strftime("%H:%M")
            st.session_state.guestbook.insert(
                0, {"name": name, "msg": msg, "time": now}
            )
            st.success("방명록이 등록됐어!")
          else:
            st.warning("이름과 한마디를 모두 입력해 줘!")

      st.write("")
      st.markdown(f"**남겨진 메시지 ({len(st.session_state.guestbook)})**")
      for entry in st.session_state.guestbook:
        with st.container(border=True):
          st.markdown(f"**{entry['name']}**  `{entry['time']}`")
          st.write(entry["msg"])
    else:
      st.markdown(f"**📝 한마디 방명록 ({len(st.session_state.guestbook)})**")
      st.caption("친구들의 응원 메시지 보기 & 남기기")
      if st.button("크게 보기", key="btn_guestbook", use_container_width=True):
        st.session_state.active_section = "guestbook"
        st.rerun()


# --- 메인 화면 레이아웃: 왼쪽 큰 영역(2.5) + 오른쪽 미니 사이드바(1) ---
main_col, side_col = st.columns([2.5, 1])

sections = {
    "intro": render_intro,
    "hobby": render_hobby,
    "guestbook": render_guestbook,
}

active = st.session_state.active_section

# 왼쪽 큰 화면에 현재 선택된 섹션 표시
with main_col:
  sections[active](is_main=True)

# 오른쪽 작은 화면에 나머지 섹션들을 미니 카드로 표시
with side_col:
  st.caption("👇 다른 메뉴 크게 보기")
  for key, func in sections.items():
    if key != active:
      func(is_main=False)
from pathlib import Path

st.divider()

video = Path(__file__).parent / "my_video.mp4"
left, center, right = st.columns([1, 2, 1])
with center:
    with st.container(border=True):
        st.subheader("🎬 햄스터와 비둘기")
        if video.exists():
            st.video(str(video))
            st.caption("AI(Google Flow)로 만든 영상입니다.")
        else:
            st.info("영상 파일(my_video.mp4)을 찾을 수 없어요.")
