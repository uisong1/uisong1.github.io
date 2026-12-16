# 유튜브 제목 어그로 지수: 어그로 제목은 정말 통할까?

**김의송** · AI데이터분석및실습 기말 프로젝트 (미니 튜토리얼)

### 👉 [튜토리얼 보기](https://uisong1.github.io/youtube-aggro-index/)

뉴스·게임·테크·먹방 4개 분야의 한국 유튜브 채널 48개에서 2023~2026년 영상 16,391개를 모아, 어그로 제목과 조회수의 관계를 분석했다. 데이터 수집부터 통계 검정, 머신러닝까지 따라 할 수 있는 튜토리얼이다.

## 결론

- 영상 하나하나를 독립으로 보면 뉴스의 어그로 제목은 평소의 1.19배로 유의했다. 그런데 같은 채널 영상끼리 닮았다는 점을 고려하면 p = 0.14가 되어 "있다고 말하기 어렵다"가 된다.
- 게임·테크·먹방은 어떤 방법으로 봐도 효과가 없고, 있더라도 ±10% 안팎이다.
- 뉴스의 낚시 괄호([단독]·[속보])와 이모지는 제목 내용을 통제해도(Double ML) 남지만, 쓰는 채널이 적고 영상 형식과 겹친다.
- 제목으로 '평소보다 잘 될 영상'을 맞히는 모델은 어그로 기호가 아니라 단어, 즉 무엇을 다루는지로 맞혔다. 처음 보는 채널에서는 대체로 성능이 떨어졌고(게임은 거의 동전 던지기), 테크만 예외였다.

## 쓴 방법

| 단계 | 방법 |
|---|---|
| 수집·저장 | YouTube Data API v3, SQLite (`to_sql`, SQL 조인) |
| 전처리 | 정규식으로 어그로 특징 7개, Kiwi 형태소 분석, 채널별 불용어 |
| 통계 | Welch t-검정, 카이제곱, Bonferroni 보정, 채널-연도 고정효과 + 채널 군집 표준오차, 채널 안 순열검정, Double ML, specification curve(분야별 54개 분석) |
| 머신러닝 | TF-IDF + 나이브 베이즈·로지스틱 회귀·랜덤 포레스트, 시간 분할·채널 분할(GroupKFold), ablation, Ridge R² |
| 웹페이지 | nbconvert + 직접 만든 CSS·JS (목차, 진행 막대, 제목 어그로 측정기) |

## 파일

| 파일 | 내용 |
|---|---|
| [`youtube-aggro-index/index.html`](youtube-aggro-index/index.html) | 튜토리얼 웹페이지 (노트북을 HTML로 변환한 것) |
| [`youtube-aggro-index/tutorial.ipynb`](youtube-aggro-index/tutorial.ipynb) | 튜토리얼 노트북 (코드와 실행 결과 포함) |
| [`youtube-aggro-index/make_html.py`](youtube-aggro-index/make_html.py) | 노트북을 웹페이지로 바꾸는 스크립트 |
| [`youtube-aggro-index/requirements.txt`](youtube-aggro-index/requirements.txt) | 필요한 패키지 |
| `youtube-aggro-index/figures/` | 노트북 맨 위에 쓰는 그림 |

## 따라 하기

1. 패키지 설치: `pip install -r youtube-aggro-index/requirements.txt`
2. [YouTube Data API v3](https://developers.google.com/youtube/v3/getting-started) 키를 발급받아 노트북과 같은 폴더의 `.env` 파일에 `YOUTUBE_API_KEY=발급받은키`를 적는다.
3. `tutorial.ipynb`를 Run All 한다. 처음에는 API로 수집해서 `data/`에 저장하고, 그다음부터는 저장된 파일을 쓴다.
4. 웹페이지 다시 만들기: `python make_html.py tutorial.ipynb index.html`

API 키와 수집한 원본 데이터는 보안과 YouTube API 정책 때문에 올리지 않았다. 코드, 집계 결과, 그래프만 공개한다.
