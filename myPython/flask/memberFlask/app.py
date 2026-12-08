# app.py

# python -m pip install --upgrade pip
# pip install -r requirements.txt

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql

app = Flask(__name__)
# 서버가 "내가 발급한 그대로인지"를 확인할 수단이 필요합니다. 그 확인에 쓰는 비밀값이 secret_key
app.secret_key = 'dev-secret-key'  # 세션 암호화 키 (실습용)

# DB 접속 정보
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '1234',
    'db': 'mydb',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor,  # 결과를 dict로 받기
}


def get_conn():
    """DB 연결 객체 반환"""
    return pymysql.connect(**DB_CONFIG)


@app.route('/')
def index():
    # 로그인 여부는 세션으로 판단
    return render_template('index.html', name=session.get('name'))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'GET':
        return render_template('signup.html')

    # 폼 데이터 받기
    user_id = request.form['id']
    pwd = request.form['pwd']
    name = request.form['name']
    age = request.form.get('age') or None

    conn = get_conn()
    try:
        with conn.cursor() as cur: # with는 블록이 끝나면 자원을 자동으로 정리(close): cur.close()
            # 아이디 중복 확인
            cur.execute('SELECT id FROM member WHERE id = %s', (user_id,))
            if cur.fetchone():
                return render_template('signup.html', msg='이미 존재하는 아이디입니다.')

            # 비밀번호는 해시로 저장
            cur.execute(
                'INSERT member (id, pwd, name, age) VALUES (%s, %s, %s, %s)',
                (user_id, generate_password_hash(pwd), name, age),
            )
        conn.commit()
    finally:
        conn.close()

    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    user_id = request.form['id']
    pwd = request.form['pwd']

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT * FROM member WHERE id = %s', (user_id,))
            user = cur.fetchone()
    finally:
        conn.close()

    # 회원 존재 + 비밀번호 일치 확인
    if user and check_password_hash(user['pwd'], pwd):
        session['id'] = user['id']
        session['name'] = user['name']
        return redirect(url_for('index'))

    return render_template('login.html', msg='아이디 또는 비밀번호가 틀렸습니다.')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
