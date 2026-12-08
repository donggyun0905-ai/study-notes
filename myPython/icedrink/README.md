# 음료 · 빙과류 일별 판매량 예측 (IceDrink)

배추 가격 예측(Vegita)과 같은 구조의 선형회귀 + Flask 예제. 화면은 Tailwind CSS(Play CDN)로 만들었습니다.
버전 1(기본 모델)과 버전 2(특성 공학으로 개선한 모델)를 각각 학습 · 서비스할 수 있습니다.

| | 버전 1 | 버전 2 |
|---|---|---|
| 학습 | `data/train.py` → `model/saved_model.pkl` | `data/train2.py` → `model/saved_model2.pkl` |
| 입력 | 최고기온, 불쾌지수, 강수확률, 요일(월=0 … 일=6) | 최고기온, 불쾌지수, 강수확률, **weekend**(토·일=1), **heat**(18℃를 넘은 만큼) |
| 점수 | MSE 868.3 · R² 0.742 | MSE 99.6 · R² 0.972 |
| 서버 · 화면 | `server.py` + `templates/index.html` (오렌지) | `server2.py` + `templates/index2.html` (핑크, '버전 2' 배지) |

- 출력 3개: 아이스 아메리카노 · 맥주 · 아이스크림 하루 판매량 (LinearRegression 하나로 한 번에)
- 웹 화면에서 불쾌지수를 비우면 최고기온 + 상대습도로 계산 (server.py / server2.py의 make_features)
- 결과 카드에 상품 이미지 표시 (`static/img/*.svg`)

```
IceDrink/
├── data/
│   ├── icedrink.csv              # 학습 데이터 (2010-01-01 ~ 2026-11-05, 6,153일)
│   ├── train.py                  # 버전 1: 모델 학습 · 평가 · 저장
│   ├── testing.py                # 버전 1: 저장된 모델 로딩 테스트
│   ├── train2.py                 # 버전 2: weekend · heat 특성 추가 → saved_model2.pkl
│   └── graph.py                  # 개선 전 · 후 MSE · R² 비교 그래프 → graph.png
├── model/
│   ├── saved_model.pkl           # 버전 1 모델 (입력 4개)
│   └── saved_model2.pkl          # 버전 2 모델 (입력 5개)
├── scripts/build_icecream_csv.py # CSV 생성기 (Open-Meteo 기상 + 합성 판매량)
├── static/img/                   # 상품 이미지: americano.svg, beer.svg, icecream.svg
├── templates/
│   ├── index.html                # 버전 1 화면 (오렌지)
│   └── index2.html               # 버전 2 화면 (핑크)
├── server.py                     # 버전 1 Flask 서버 (포트 80)
├── server2.py                    # 버전 2 Flask 서버 (포트 80)
└── requirements.txt
```

## 실행
```
pip install -r requirements.txt
pip install matplotlib   # graph.py를 실행할 때만 필요

cd data
python train.py        # MSE 868.3 · R² 0.742 → ../model/saved_model.pkl
python testing.py      # 30℃ · 불쾌지수 82 · 강수확률 10% · 토요일 예측
python train2.py       # MSE 99.6 · R² 0.972 → ../model/saved_model2.pkl
python graph.py        # 개선 전 · 후 비교 그래프 (화면 표시 + graph.png 저장)

cd ..
python server.py       # 버전 1  http://127.0.0.1
python server2.py      # 버전 2  http://127.0.0.1
```
- 학습 파일은 `data` 폴더에서, 서버는 프로젝트 루트에서 실행합니다(상대경로 `../model/`, `./model/`).
- `server.py`와 `server2.py`는 둘 다 포트 80을 씁니다. 동시에 띄우려면 한쪽의 `port=`를 바꾸세요(예: 5001).
- Tailwind Play CDN을 쓰므로 인터넷 연결이 필요합니다(연결이 없으면 디자인 없이 동작).
- graph.py의 한글 글꼴은 Windows `Malgun Gothic` 기준입니다(macOS는 `AppleGothic`).

## 데이터 다시 만들기
```
python scripts/build_icecream_csv.py   # → data/icedrink.csv
```
※ 판매량은 수업용 합성 데이터입니다. 실행한 날까지의 기상 데이터를 받으므로, 다시 만들면 행 수와 점수가 조금 달라집니다.
