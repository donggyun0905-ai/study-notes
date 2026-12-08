# 모아몰 AI API 서버 (Flask, 포트 5001) — JSP의 AIClient가 호출
#   GET  /health                       서버 · DB 상태
#   POST /segment/elbow?kmin=2&kmax=8  k별 inertia · 실루엣
#   POST /segment/run?k=5              세그먼트 계산 · 저장 → run_id
#   GET  /segment/plot/<run_id>        PCA 산점도 PNG (확인용)
#
# 이 파일은 '창구' 역할만 합니다.
#   JSP(관리자 화면) → HTTP 요청 → 여기(server.py) → segment_engine.py의 함수 호출 → 결과를 JSON으로 돌려줌
#   실제 계산은 전부 segment_engine.py가 하고, 여기서는 요청 값 확인과 응답 형식만 책임집니다.
import os

from flask import Flask, jsonify, request, send_file

import segment_engine as eng        # 계산 엔진 (명령줄 실행과 같은 함수를 그대로 사용)

app = Flask(__name__)
app.json.ensure_ascii = False      # 한글을 \uXXXX로 바꾸지 않음
app.json.sort_keys = False


@app.get("/health")
def health():
    # ─────────────────────────────────────────────
    # [서버 상태 확인]  GET /health
    # "AI 서버가 살아 있나? DB에도 연결되나?"를 확인하는 함수입니다.
    # - DB에 접속해서 주문 수를 세어 봅니다.
    # - 성공하면 {"ok": true, "db": true, "orders": 12902} 처럼 응답
    # - DB가 꺼져 있으면 503(서비스 사용 불가) 코드와 오류 메시지를 응답
    # JSP 쪽에서 버튼을 활성화하기 전에 먼저 불러 보는 용도로 씁니다.
    # ─────────────────────────────────────────────
    try:
        with eng.connect() as con, con.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM orders")
            orders = cur.fetchone()[0]
        return jsonify({"ok": True, "db": True, "orders": orders})
    except Exception as e:
        return jsonify({"ok": False, "db": False, "error": str(e)}), 503


@app.post("/segment/elbow")
def api_elbow():
    # ─────────────────────────────────────────────
    # [적당한 군집 수 찾기]  POST /segment/elbow?kmin=2&kmax=8
    # 고객을 몇 그룹(k)으로 나누는 게 좋을지 비교표를 만들어 주는 함수입니다.
    # - 주소 뒤의 kmin, kmax 값을 읽습니다. (안 보내면 2와 8)
    # - 범위가 이상하면(예: kmin이 kmax보다 큼) 400(잘못된 요청)으로 거절
    # - 정상이면 k마다 inertia · 실루엣 점수를 계산해 목록으로 돌려줌
    # ※ DB에는 아무것도 저장하지 않습니다. '구경용' 분석입니다.
    # ─────────────────────────────────────────────
    kmin = request.args.get("kmin", 2, type=int)
    kmax = request.args.get("kmax", 8, type=int)
    if not 2 <= kmin <= kmax <= 10:
        return jsonify({"ok": False, "error": "k 범위는 2~10"}), 400
    return jsonify({"ok": True, "rows": eng.elbow(kmin, kmax)})


@app.post("/segment/run")
def api_run():
    # ─────────────────────────────────────────────
    # [세그먼트 계산 시작]  POST /segment/run?k=5
    # 관리자 화면의 '세그먼트 계산 시작' 버튼을 누르면 실행되는 함수입니다.
    # - 주소 뒤의 k 값을 읽습니다. (안 보내면 5그룹)
    # - k가 2~8 밖이면 400으로 거절
    # - 엔진의 run_segment(k)를 불러 계산하고 DB에 저장
    # - 성공하면 200과 run_id(이번 실행 번호), 실패하면 500과 오류 메시지
    # ※ 명령줄의 'python segment_engine.py run --k 5'와 똑같은 일을 합니다.
    # ─────────────────────────────────────────────
    k = request.args.get("k", 5, type=int)
    if not 2 <= k <= 8:
        return jsonify({"ok": False, "error": "k는 2~8"}), 400
    res = eng.run_segment(k)
    return jsonify(res), (200 if res["ok"] else 500)


@app.get("/segment/plot/<int:run_id>")
def api_plot(run_id):
    # ─────────────────────────────────────────────
    # [산점도 그림 보기]  GET /segment/plot/3
    # 세그먼트 계산 때 만들어 둔 그림(static/segment_3.png)을 보내 주는 함수입니다.
    # - 주소의 숫자(run_id)로 파일 이름을 만듭니다.
    # - 파일이 없으면 404(찾을 수 없음)
    # - 있으면 PNG 이미지를 그대로 전송 → 브라우저에서 바로 볼 수 있음
    # ※ 관리자 화면은 DB의 pc1 · pc2 값으로 직접 그리므로, 이 그림은 개발 중 확인용입니다.
    # ─────────────────────────────────────────────
    path = os.path.join(eng.STATIC, f"segment_{run_id}.png")
    if not os.path.exists(path):
        return jsonify({"ok": False, "error": "그림이 없어요"}), 404
    return send_file(path, mimetype="image/png")


@app.errorhandler(Exception)
def on_error(e):
    # ─────────────────────────────────────────────
    # [공통 오류 처리]
    # 위 함수들에서 예상하지 못한 오류가 나면 Flask가 이 함수를 대신 부릅니다.
    # 원래는 HTML 오류 페이지가 나가는데, 그러면 JSON을 기다리던 JSP가 해석하지 못해 깨집니다.
    # 그래서 어떤 오류든 항상 {"ok": false, "error": "..."} 모양의 JSON으로 통일해서 응답합니다.
    # ─────────────────────────────────────────────
    # DB가 꺼져 있어도 항상 JSON으로 응답 → JSP 쪽 처리가 깨지지 않음
    return jsonify({"ok": False, "error": str(e)}), 500


if __name__ == "__main__":
    # 'python server.py'로 직접 실행했을 때만 서버를 켭니다.
    # 0.0.0.0 = 다른 PC(또는 Docker의 Tomcat)에서도 접속 가능, 포트는 환경 변수 PORT가 없으면 5001
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5001")), debug=False)