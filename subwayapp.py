import os
import platform
from datetime import date
import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import streamlit as st

st.set_page_config(
    page_title="서울지하철 승하차 분석 대시보드",
    page_icon="🚇",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-title {
        text-align: center;
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(90deg, #1E3A8A 0%, #3B82F6 50%, #0EA5E9 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        padding-top: 0.5rem;
    }
    .sub-caption {
        text-align: center;
        color: #64748B;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #64748B;
        font-weight: 600;
        font-size: 0.9rem;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #0F172A;
        font-weight: 700;
    }
    .rank-card {
        background: linear-gradient(135deg, #F8FAFC 0%, #F1F5F9 100%);
        border-left: 5px solid #3B82F6;
        padding: 18px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.03);
    }
    .rank-card.gold { border-left-color: #F59E0B; }
    .rank-card.silver { border-left-color: #94A3B8; }
    .rank-card.bronze { border-left-color: #D97706; }
</style>
""", unsafe_allow_html=True)

if "seoulkey" in st.secrets:
    인증키 = st.secrets["seoulkey"]
else:
    try:
        import dotenv
        dotenv.load_dotenv()
    except ImportError:
        pass
    인증키 = os.getenv("seoulkey")
font_path = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"
if os.path.exists(font_path):
    fm.fontManager.addfont(font_path)
    plt.rc('font', family='NanumGothic')
elif platform.system() == 'Windows':
    plt.rc('font', family='Malgun Gothic')
elif platform.system() == 'Darwin':
    plt.rc('font', family='AppleGothic')
else:
    plt.rc('font', family='NanumGothic')
plt.rcParams['axes.unicode_minus'] = False

with st.sidebar:
    st.markdown("### 📅 조회 조건 설정")
    selected_date = st.date_input("사용일자 선택", value=date(2026, 1, 1))
    st.caption("원하는 날짜를 선택하면 서울시 공공데이터 API에서 실시간으로 승하차 통계를 불러옵니다.")

st.markdown("<div class='main-title'>🚇 서울지하철 승하차 분석 웹 대시보드</div>", unsafe_allow_html=True)
st.markdown(f"<div class='sub-caption'>Seoul Metro Ridership Analytics · 기준일자: {selected_date.strftime('%Y-%m-%d')}</div>", unsafe_allow_html=True)

with st.expander("📘 프로젝트 설명서 보기 (클릭하여 펼치기)", expanded=False):
    st.markdown("""
    - **데이터 출처**: 서울시 열린데이터광장 `CardSubwayStatsNew` 공공 API를 연동하여 일별 지하철 승하차 인원을 실시간 수집합니다.
    - **사용 방법**: 좌측 사이드바의 달력 위젯에서 조회하고자 하는 날짜를 선택하면 대시보드 전체 지표가 즉시 갱신됩니다.
    - **주요 기능**: 일일 데이터 무결성 진단, 승객 수 핵심 통계(KPI), 최다 이용 상위 3개 역 및 상위 10개 역(호선) 복합 차트를 제공합니다.
    """)

st.error('README.md 파일에서 더 자세한 프로젝트 설명을 볼수 있습니다. [우측 상단에 깃허브 아이콘 클릭]')

st.divider()

if not 인증키:
    st.error("API 인증키(`seoulkey`)가 설정되지 않았습니다. Streamlit Secrets 또는 `.env` 파일을 확인해 주세요.")
    st.stop()

use_ymd = selected_date.strftime("%Y%m%d")
url = f'http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/1/1000/{use_ymd}/'

with st.spinner("서울시 지하철 승하차 데이터를 불러오는 중입니다..."):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
    except Exception:
        st.error("데이터를 가져오는 중 오류가 발생했습니다. 네트워크 또는 API 키를 확인해 주세요.")
        st.stop()

if 'CardSubwayStatsNew' not in data or 'row' not in data['CardSubwayStatsNew'] or not data['CardSubwayStatsNew']['row']:
    st.warning("선택하신 사용일자의 데이터가 아직 집계되지 않았거나 존재하지 않습니다.")
    st.stop()

rows = data['CardSubwayStatsNew']['row']
df = pd.DataFrame(rows)
df['USE_YMD'] = df['USE_YMD'].astype(str)
df['SBWY_ROUT_LN_NM'] = df['SBWY_ROUT_LN_NM'].astype(str)
df['SBWY_STNS_NM'] = df['SBWY_STNS_NM'].astype(str)
df['GTON_TNOPE'] = pd.to_numeric(df['GTON_TNOPE']).astype(int)
df['GTOFF_TNOPE'] = pd.to_numeric(df['GTOFF_TNOPE']).astype(int)
df['REG_YMD'] = df['REG_YMD'].astype(str)
df['총승객수'] = df['GTON_TNOPE'] + df['GTOFF_TNOPE']

st.markdown("#### 📊 핵심 지표 요약 (KPI)")
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("수집된 역/노선", f"{len(df):,} 개")
c2.metric("결측치", f"{df.isnull().sum().sum()} 개")
c3.metric("중복 행", f"{df.duplicated().sum()} 개")
c4.metric("최대 총승객수", f"{df['총승객수'].max():,} 명")
c5.metric("최소 총승객수", f"{df['총승객수'].min():,} 명")
c6.metric("평균 총승객수", f"{df['총승객수'].mean():,.0f} 명")

st.write("")

st.markdown("#### 🏆 역명별 총승객수 TOP 3")
top3_stations = df.groupby('SBWY_STNS_NM')['총승객수'].sum().sort_values(ascending=False).head(3)
medals = [("🥇 1위", "gold"), ("🥈 2위", "silver"), ("🥉 3위", "bronze")]
rank_cols = st.columns(3)

for col, (medal_label, style_cls), (station, total) in zip(rank_cols, medals, top3_stations.items()):
    with col:
        st.markdown(f"""
        <div class="rank-card {style_cls}">
            <div style="font-size: 0.9rem; color: #475569; font-weight: 700;">{medal_label}</div>
            <div style="font-size: 1.45rem; font-weight: 800; color: #0F172A; margin: 4px 0;">{station}역</div>
            <div style="font-size: 1.05rem; color: #2563EB; font-weight: 700;">총 {total:,} 명</div>
        </div>
        """, unsafe_allow_html=True)

st.write("")

tab1, tab2 = st.tabs(["📈 상위 10개 역(호선) 시각화 분석", "📋 전체 역별 승하차 데이터 명세"])

with tab1:
    df['역명(호선명)'] = df['SBWY_STNS_NM'] + '(' + df['SBWY_ROUT_LN_NM'] + ')'
    top10 = (
        df.groupby('역명(호선명)')[['GTON_TNOPE', 'GTOFF_TNOPE', '총승객수']]
        .sum()
        .sort_values(by='총승객수', ascending=False)
        .head(10)
    )

    fig, ax1 = plt.subplots(figsize=(13, 5.5), dpi=120)
    fig.patch.set_facecolor('#FFFFFF')
    ax1.set_facecolor('#F8FAFC')

    bars = ax1.bar(
        top10.index,
        top10['총승객수'],
        width=0.55,
        color='#60A5FA',
        edgecolor='#3B82F6',
        linewidth=1,
        alpha=0.85,
        label='총승객수',
        zorder=2
    )
    ax1.set_ylabel('총승객수 (명)', fontsize=11, fontweight='bold', color='#1E3A8A')
    ax1.set_xticks(range(len(top10.index)))
    ax1.set_xticklabels(top10.index, rotation=30, ha='right', fontsize=10, fontweight='bold', color='#334155')
    ax1.grid(axis='y', linestyle='--', alpha=0.5, color='#CBD5E1', zorder=1)
    ax1.spines['top'].set_visible(False)

    ax2 = ax1.twinx()
    ax2.plot(
        top10.index,
        top10['GTON_TNOPE'],
        color='#F97316',
        marker='o',
        markersize=7,
        markerfacecolor='#FFFFFF',
        markeredgewidth=2,
        linewidth=2.2,
        label='승차총승객수',
        zorder=3
    )
    ax2.plot(
        top10.index,
        top10['GTOFF_TNOPE'],
        color='#10B981',
        marker='s',
        markersize=6.5,
        markerfacecolor='#FFFFFF',
        markeredgewidth=2,
        linewidth=2.2,
        label='하차총승객수',
        zorder=3
    )
    ax2.set_ylabel('승·하차 승객수 (명)', fontsize=11, fontweight='bold', color='#334155')
    max_single = max(top10['GTON_TNOPE'].max(), top10['GTOFF_TNOPE'].max(), 140000)
    ax2.set_ylim(0, int(max_single * 1.15))
    ax2.spines['top'].set_visible(False)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax2.legend(
        lines1 + lines2,
        labels1 + labels2,
        loc='upper right',
        frameon=True,
        facecolor='#FFFFFF',
        edgecolor='#E2E8F0',
        fontsize=10
    )

    formatted_date = f"{use_ymd[:4]}년 {use_ymd[4:6]}월 {use_ymd[6:8]}일"
    plt.title(
        f"[{formatted_date}] 지하철 역명(호선명) 기준 승하차 인원 TOP 10",
        fontsize=14,
        fontweight='bold',
        color='#0F172A',
        pad=16
    )

    plt.tight_layout()
    st.pyplot(fig)

with tab2:
    display_df = df[['SBWY_ROUT_LN_NM', 'SBWY_STNS_NM', 'GTON_TNOPE', 'GTOFF_TNOPE', '총승객수']].sort_values(
        by='총승객수', ascending=False
    ).reset_index(drop=True)
    display_df.columns = ['호선명', '역명', '승차총승객수', '하차총승객수', '총승객수']

    st.dataframe(
        display_df,
        use_container_width=True,
        height=450,
        column_config={
            "승차총승객수": st.column_config.NumberColumn(format="%d 명"),
            "하차총승객수": st.column_config.NumberColumn(format="%d 명"),
            "총승객수": st.column_config.ProgressColumn(
                "총승객수 (비율)",
                format="%d 명",
                min_value=0,
                max_value=int(display_df['총승객수'].max()),
            ),
        },
    )
