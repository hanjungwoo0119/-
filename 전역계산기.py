import calendar
import datetime
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="군대 전역 계산기",
    page_icon="🎖️",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent

BRANCH_INFO = {
    "육군": {
        "months": 18,
        "slogan": "단결! 튼튼한 육군",
        "accent": "#2E5A27",
        "badge": "ARMY · 18M",
        "image_path": BASE_DIR / "images" / "army.jpg",
    },
    "해군": {
        "months": 20,
        "slogan": "필승! 바다를 지키는 해군",
        "accent": "#1B3B6F",
        "badge": "NAVY · 20M",
        "image_path": BASE_DIR / "images" / "navy.jpg",
    },
    "공군": {
        "months": 21,
        "slogan": "보라매! 하늘을 지키는 공군",
        "accent": "#2563EB",
        "badge": "AIR FORCE · 21M",
        "image_path": BASE_DIR / "images" / "airforce.jpg",
    },
    "해병대": {
        "months": 18,
        "slogan": "귀신 잡는 해병! 무적해병",
        "accent": "#B91C1C",
        "badge": "ROKMC · 18M",
        "image_path": BASE_DIR / "images" / "rokmc.jpg",
    },
}


def add_months(d: datetime.date, months: int) -> datetime.date:
    year = d.year + (d.month - 1 + months) // 12
    month = (d.month - 1 + months) % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    day = min(d.day, last_day)
    return datetime.date(year, month, day)


def calculate_discharge_date(enlist_date: datetime.date, months: int) -> datetime.date:
    target = add_months(enlist_date, months)
    last_day_of_target_month = calendar.monthrange(target.year, target.month)[1]
    if enlist_date.day > last_day_of_target_month:
        return datetime.date(target.year, target.month, last_day_of_target_month)
    return target - datetime.timedelta(days=1)


# 상단 중앙 "충성" 출력
st.markdown(
    '<div style="text-align: center; padding: 18px 0 6px 0;">'
    '<div style="font-size: 5rem; font-weight: 900; letter-spacing: 0.25em; line-height: 1.1; color: #111827;">충성</div>'
    '<div style="font-size: 1.05rem; color: #6B7280; margin-top: 6px;">군별 복무기간에 따른 전역 예정일을 계산해 보세요</div>'
    "</div>",
    unsafe_allow_html=True,
)

st.divider()

# 군 선택 창
st.markdown(
    "<h3 style='text-align: center; margin-bottom: 8px;'>군(軍)을 선택하세요</h3>",
    unsafe_allow_html=True,
)

_, center_col, _ = st.columns([1, 2, 1])
with center_col:
    selected_branch = st.radio(
        "군 선택",
        options=["육군", "해군", "공군", "해병대"],
        horizontal=True,
        label_visibility="collapsed",
    )

st.divider()

branch_data = BRANCH_INFO[selected_branch]

col_char, col_info = st.columns([1, 1.3], gap="large", vertical_alignment="center")

with col_char:
    img_file = branch_data["image_path"]
    if img_file.exists():
        st.image(str(img_file), width=280)
    else:
        st.warning(f"이미지 파일이 없습니다: `{img_file}`")

    st.markdown(
        f'<div style="margin-top:8px;">'
        f'<span style="padding:4px 12px; border-radius:999px; background:{branch_data["accent"]}; '
        f'color:white; font-weight:700; font-size:0.9rem;">{branch_data["badge"]}</span>'
        f'<div style="margin-top:8px; font-weight:700; color:{branch_data["accent"]}; font-size:1.1rem;">'
        f'{branch_data["slogan"]}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

with col_info:
    st.subheader(f"{selected_branch} 전역일 계산 ({branch_data['months']}개월 복무)")

    enlist_date = st.date_input(
        "입대날짜 선택",
        value=datetime.date.today(),
        min_value=datetime.date(2000, 1, 1),
        max_value=datetime.date(2035, 12, 31),
    )

    discharge_date = calculate_discharge_date(enlist_date, branch_data["months"])
    today = datetime.date.today()

    st.markdown("---")
    m1, m2 = st.columns(2)
    m1.metric("입대날짜", enlist_date.strftime("%Y년 %m월 %d일 (%a)"))
    m2.metric("전역날짜", discharge_date.strftime("%Y년 %m월 %d일 (%a)"))

    total_days = max((discharge_date - enlist_date).days + 1, 1)
    if today < enlist_date:
        days_until_enlist = (enlist_date - today).days
        st.info(f"입대까지 **{days_until_enlist}일** 남았습니다. (총 복무일수: 약 {total_days}일)")
    elif today <= discharge_date:
        served_days = (today - enlist_date).days + 1
        remaining_days = (discharge_date - today).days
        progress = min(max(served_days / total_days, 0.0), 1.0)
        st.success(
            f"전역까지 **D-{remaining_days}** 남았습니다! "
            f"(현재 {served_days}일 복무 / 진행률 {progress * 100:.1f}%)"
        )
        st.progress(progress)
    else:
        st.balloons()
        st.success(f"이미 **{discharge_date.strftime('%Y년 %m월 %d일')}**에 전역을 완료하셨습니다! 전역 축하합니다.")