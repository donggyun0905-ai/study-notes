# server2.py : 음료 · 빙과류 하루 판매량 예측 웹 서비스 (Flask) — train2.py 모델(saved_model2.pkl)용
#   입력 5개: 최고기온, 불쾌지수, 강수확률, weekend(주말 여부), heat(18℃ 넘은 만큼)

'''
pip install flask

python server2.py   →  http://127.0.0.1  (포트 80)
'''

import numpy as np
import pandas as pd
import joblib
from flask import Flask, render_template, request

app = Flask(__name__)

# 서버가 시작될 때 딱 한 번 모델을 불러옴 (요청마다 불러오지 않음)
model = joblib.load('./model/saved_model2.pkl')

YOIL = ['월', '화', '수', '목', '금', '토', '일']           # weekday: 월=0 ... 일=6
PRODUCTS = [('아이스 아메리카노', '잔'), ('맥주', '캔'), ('아이스크림', '개')]   # 모델 출력 순서와 같게


def make_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    # 불쾌지수 = 기온과 상대습도로 계산 (기상청 식)
    T, RH = out["temp_max_c"], out["rh"]
    out["discomfort_index"] = 0.81 * T + 0.01 * RH * (0.99 * T - 14.3) + 46.3
    return out

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template('index2.html', yoils=YOIL)

    # POST: form의 name 속성값: temp_max, precip_prob, weekday, discomfort_index
    temp_max = float(request.form['temp_max'])
    precip_prob = float(request.form['precip_prob'])
    weekday = int(request.form['weekday'])

    # 불괘지수: 입력했으면 그대로, 비어 있으면 최고기온 + 상대습도로 계산, 둘다 비어 있으면 오류 메세지
    di_text = request.form.get('discomfort_index', '').strip()
    rh_text = request.form.get('rh', '').strip()
    if di_text != '':
        discomfort_index = float(di_text)
        di_note = '직접 입력'
    elif rh_text != '':
        df = pd.DataFrame({'temp_max_c': [temp_max], 'rh': [float(rh_text)]})
        discomfort_index = round(float(make_features(df)['discomfort_index'][0]), 1)
        di_note = f'상대습도 {rh_text}%로 계산'
    else:
        return render_template('index.html', yoils=YOIL, form=request.form,
                               error='불쾌지수 또는 상대습도 중 하나는 입력해 주세요.')

    # 요일을 입력하면 같은 날씨로 예측 -> 월~일을 한번 예측
    heat = max(temp_max -18, 0)
    week_x = np.array([[temp_max, discomfort_index, precip_prob,
                        1 if d >=5 else 0, # weekend: 토(5), 일(6)이면 1, 평일이면 0
                        heat] for d in range(7)])
    week_pred = model.predict(week_x)                  # 7행 × 3열 [아메리카노, 맥주, 아이스크림]
    week_pred = np.clip(week_pred, 0, None)         # 판매량은 음수가 될 수 없으므로 0보다 작으면 0으로

    # 상품별 결과 정리: 고른 요일의 판매량 + 요일별 막대그래프용 7개 값
    products = []
    for i, (name, unit) in enumerate(PRODUCTS):
        week = [round(v) for v in week_pred[:, i]]
        products.append({'name': name, 'unit': unit, 'count': week[weekday],
                         'week': week, 'max': max(week) or 1})

    return render_template('index2.html', yoils=YOIL, form=request.form,
                               weekday=weekday, discomfort_index=discomfort_index, di_note=di_note,
                               products=products)

if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=True, port=80)
