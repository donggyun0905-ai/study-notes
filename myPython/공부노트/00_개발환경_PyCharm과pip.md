# 00. 개발환경 — PyCharm · pip · 실행 위치

파이썬 수업 내내 반복해서 부딪힌 환경 문제를 한곳에 모았습니다. (교안: `Python_PyCharm_개발환경구축_교안.pdf`)

---

## 1. 라이브러리 설치 — pip

```
python -m pip install --upgrade pip     # pip 자체를 먼저 최신으로
pip install numpy pandas matplotlib     # 여러 개를 한 줄에
pip install -r requirements.txt         # 프로젝트가 적어 둔 목록을 한 번에
```

| 명령 | 언제 |
|---|---|
| `pip install 이름` | 수업에서 새 라이브러리를 처음 쓸 때 |
| `pip install -r requirements.txt` | 남의 프로젝트(zip)를 받아서 처음 실행할 때 |
| `pip install scikit-learn==1.8.0` | 교안과 결과가 다를 때 버전을 맞춤 (3-3.py에서 실제로 겪음) |

> **표준 라이브러리는 설치가 필요 없습니다** — `turtle`, `random`, `math`, `re`, `csv`, `json`, `datetime`은 파이썬에 들어 있습니다. `numpy`, `pandas`, `flask`, `pymongo`, `pymysql`, `selenium`, `scikit-learn`은 pip으로 설치해야 합니다.

### 이 폴더에서 쓴 라이브러리

| 라이브러리 | 용도 | 처음 나온 곳 |
|---|---|---|
| numpy | 숫자 배열 계산 | [numpy_pandas/ex1.py](../numpy_pandas/ex1.py) |
| pandas | 표(DataFrame) 다루기, CSV 읽기·쓰기 | [numpy_pandas/ex2.py](../numpy_pandas/ex2.py) |
| matplotlib | 그래프 | [numpy_pandas/ex3.py](../numpy_pandas/ex3.py) |
| pymongo | MongoDB 접속 | [mongodb/mongoDB_03.py](../mongodb/mongoDB_03.py) |
| requests · beautifulsoup4 | 정적 페이지 크롤링 | [mongodb/mongoDB_07.py](../mongodb/mongoDB_07.py) |
| selenium · webdriver-manager | 동적 페이지 크롤링 | [crawling/ex5.py](../crawling/ex5.py) |
| flask · pymysql | 웹 서버 + MySQL | [flask/](../flask/) |
| scikit-learn · joblib | 머신러닝 모델 학습·저장 | [ml/](../ml/), [icedrink/](../icedrink/) |

## 2. matplotlib 한글 깨짐

그래프에 한글을 쓰면 네모(□)로 나옵니다. 파일 맨 위에 두 줄을 넣습니다.

```python
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Malgun Gothic'   # 윈도우 맑은 고딕 (macOS: 'AppleGothic')
plt.rcParams['axes.unicode_minus'] = False      # 한글 글꼴에서 마이너스(-)가 깨지는 것 방지
```

## 3. "파일을 못 찾는다" — 실행 위치(작업 폴더)

`pd.read_csv('icedrink.csv')`, `joblib.load('../model/saved_model.pkl')`처럼 **상대경로는 '파일이 있는 폴더'가 아니라 '실행한 폴더' 기준**입니다.

- IceDrink: 학습 파일은 `data` 폴더에서, 서버는 프로젝트 루트에서 실행 (README에 적혀 있는 이유)
- PyCharm에서 ▶ 실행하면 Run Configuration의 *Working directory* 가 기준. 안 맞으면 `FileNotFoundError`

실행 위치와 상관없이 동작하게 하려면 스크립트 폴더를 기준으로 경로를 만듭니다 (모아몰 `gen_images.py` 방식).

```python
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(BASE_DIR, "images", "product")
```

## 4. `if __name__ == '__main__':`

```python
def func1():
    print('함수를 호출함')

if __name__ == '__main__':   # 이 파일을 직접 실행할 때만 실행
    func1()
```

다른 파일이 `import` 하면 이 블록은 건너뜁니다. 모아몰 `server.py`가 `import segment_engine as eng`로 엔진 함수를 가져다 쓰면서도, `segment_engine.py`를 명령줄에서 단독 실행할 수 있는 것도 이 덕분입니다.

## 5. 비밀값은 코드·저장소에 넣지 않기

- `app.secret_key = 'dev-secret-key'`, DB 비밀번호 `1234`는 **수업용 기본값**이라 괜찮지만, 실제 서비스 키는 환경 변수로 받습니다.
- 모아몰 엔진은 `os.getenv("MOAMALL_DB_PASSWORD", "1234")`처럼 환경 변수가 없을 때만 기본값을 씁니다.
- `.env` 파일(토큰 등)은 study-notes에 복사하지 않았습니다.
