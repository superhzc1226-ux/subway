# 서울지하철 승하차 분석 웹 대시보드 (Seoul Metro Ridership Analytics)

서울시 열린데이터광장 공공 API(`CardSubwayStatsNew`)를 활용하여 일자별 서울 지하철 승·하차 인원 데이터를 수집, 검증, 분석 및 시각화하는 **Streamlit** 기반 웹 대시보드입니다.

---

## 주요 기능

1. **사이드바 날짜 선택 및 실시간 데이터 조회**
   - 좌측 사이드바의 달력 위젯(`st.date_input`)에서 조회할 일자를 선택하면 해당 일자의 데이터를 실시간으로 불러옵니다.
2. **프로젝트 요약 및 안내**
   - 상단 `expander`를 통해 데이터 출처, 사용 방법, 주요 기능을 확인할 수 있으며, GitHub 저장소의 상세 문서를 안내합니다.
3. **핵심 지표 요약(KPI)**
   - 수집된 역/노선 수, 결측치 수, 중복 행 수 등 데이터 품질 지표와 함께 역/노선별 총승객수(`승차총승객수 + 하차총승객수`)의 **최대값·최소값·평균값**을 카드 형태로 제공합니다.
4. **역명별 총승객수 TOP 3**
   - 선택된 일자 기준 역명별 총승객수 합계를 집계하여 1위~3위 역을 순위 카드 형태로 강조 표시합니다.
5. **시각화 및 전체 데이터 명세 탭**
   - **상위 10개 역(호선) 시각화 분석**: `역명(호선명)` 기준 총승객수 상위 10개 항목의 총승객수 막대그래프와 승차·하차 추세선을 이중 축(Dual Axis) 차트로 시각화합니다.
   - **전체 역별 승하차 데이터 명세**: 전체 역/노선 승·하차 현황을 정렬 가능한 데이터프레임과 총승객수 비율 진행바(`ProgressColumn`)로 제공합니다.

---

## 프로젝트 구성

```text
├── subwayapp.py        # Streamlit 메인 웹 애플리케이션 소스 코드
├── requirements.txt    # Python 의존성 패키지 목록
├── packages.txt        # Linux(Streamlit Cloud) 시스템 패키지 목록 (fonts-nanum)
├── .env                # 로컬 실행용 환경 변수 파일 (Git 제외 권장)
├── .gitignore          # Git 추적 제외 설정 (.env 등)
└── README.md           # 프로젝트 설명서
```

---

## 설치 및 실행 방법

### 1. 저장소 클론 및 패키지 설치

```bash
git clone <저장소_URL>
cd <저장소_폴더명>
pip install -r requirements.txt
```

### 2. API 인증키 설정

서울시 열린데이터광장에서 발급받은 인증키를 `seoulkey` 이름으로 설정합니다.

- **로컬 실행 시 (`.env` 파일 생성)**
  ```env
  seoulkey=발급받은_서울시_API_인증키
  ```

- **Streamlit Cloud 배포 시 (App Settings → Secrets)**
  ```toml
  seoulkey = "발급받은_서울시_API_인증키"
  ```

### 3. 웹 애플리케이션 실행

```bash
streamlit run subwayapp.py
```

---

## 사용 기술 및 데이터 출처

- **프레임워크 & 라이브러리**: `Streamlit`, `Pandas`, `Matplotlib`, `Requests`, `python-dotenv`
- **데이터 출처**: 서울시 열린데이터광장 — 서울시 지하철호선별 역별 승하차 인원 정보(`CardSubwayStatsNew`)