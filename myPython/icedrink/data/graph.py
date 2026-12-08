# data/graph.py : 개선 전(train.py) / 개선 후(train2.py) 모델의 MSE · R² 비교 그래프
'''
pip install matplotlib

실행: data 폴더에서  python graph.py   →  화면 표시 + graph.png 저장
'''

import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# 한글 글꼴 설정 (Windows: 맑은 고딕) + 마이너스 기호 깨짐 방지
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 데이터 불러오기 + 개선 특성 만들기 (train2.py와 같음)
data = pd.read_csv('icedrink.csv')
data['weekend'] = (data['weekday'] >= 5).astype(int)          # 토·일이면 1, 평일이면 0
data['heat'] = (data['temp_max_c'] - 18).clip(lower=0)        # 18℃를 넘은 만큼 (18℃ 이하면 0)

y_data = data[['sales_ice_americano', 'sales_beer', 'sales_icecream']].values

# 비교할 두 모델의 입력 특성
features = {
    '개선 전': ['temp_max_c', 'discomfort_index', 'precip_prob_est', 'weekday'],
    '개선 후': ['temp_max_c', 'discomfort_index', 'precip_prob_est', 'weekend', 'heat'],
}

# 두 모델을 같은 방법(8:2 분할, random_state=42)으로 학습 · 평가
result = {}
for name, cols in features.items():
    x_data = data[cols].values
    x_train, x_test, y_train, y_test = (
        train_test_split(x_data, y_data, test_size=0.2, random_state=42))
    lr = LinearRegression()
    lr.fit(x_train, y_train)
    y_pred = lr.predict(x_test)
    result[name] = {
        'mse': mean_squared_error(y_test, y_pred),
        'r2': lr.score(x_test, y_test),
        'y_test': y_test,
        'y_pred': y_pred,
    }
    print(f"{name}  MSE: {result[name]['mse']:.1f}  R²: {result[name]['r2']:.3f}")
# 개선 전  MSE: 868.3  R²: 0.742
# 개선 후  MSE: 99.6  R²: 0.972

names = list(result.keys())
colors = ['#94a3b8', '#f97316']            # 개선 전: 회색, 개선 후: 오렌지

fig, ax = plt.subplots(2, 2, figsize=(12, 9))
fig.suptitle('음료 · 빙과류 판매량 예측 : 개선 전 vs 개선 후', fontsize=16, fontweight='bold')

# ① MSE 막대그래프 (작을수록 좋음)
mse = [result[n]['mse'] for n in names]
bars = ax[0, 0].bar(names, mse, color=colors)
ax[0, 0].bar_label(bars, fmt='%.1f')
ax[0, 0].set_title('MSE (작을수록 좋음)')

# ② R² 막대그래프 (1에 가까울수록 좋음)
r2 = [result[n]['r2'] for n in names]
bars = ax[0, 1].bar(names, r2, color=colors)
ax[0, 1].bar_label(bars, fmt='%.3f')
ax[0, 1].set_ylim(0, 1.1)
ax[0, 1].axhline(1, color='gray', linestyle='--', linewidth=1)   # 만점(1) 기준선
ax[0, 1].set_title('R² (1에 가까울수록 좋음)')

# ③ ④ 실제값 vs 예측값 산점도 (아이스크림 기준) : 점이 빨간 대각선에 붙을수록 정확
for i, n in enumerate(names):
    a = ax[1, i]
    y_true = result[n]['y_test'][:, 2]     # 2번 열 = 아이스크림
    y_hat = result[n]['y_pred'][:, 2]
    a.scatter(y_true, y_hat, s=8, alpha=0.4, color=colors[i])
    lim = [0, y_true.max() * 1.05]
    a.plot(lim, lim, color='red', linewidth=1)                    # 예측 = 실제 인 대각선
    a.set_title(f"{n} : 아이스크림 실제 vs 예측 (R² {result[n]['r2']:.3f})")
    a.set_xlabel('실제 판매량')
    a.set_ylabel('예측 판매량')

plt.tight_layout()
plt.savefig('graph.png', dpi=120)          # 그림 파일로도 저장
plt.show()
