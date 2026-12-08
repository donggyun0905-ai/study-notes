# app.py
# pip install -r requirements.txt

from flask import Flask, render_template, request, redirect, url_for
import pymysql

app = Flask(__name__)

# DB 접속 정보 (schema.sql의 DB 이름과 같아야 함)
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
    """메모 목록 (최신순)"""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute('SELECT id, content, created_at FROM memo ORDER BY id DESC')
            memos = cur.fetchall() # 실행한 SELECT 결과의 모든 행리턴
    finally:
        conn.close()
    return render_template('index.html', memos=memos)
	'''
	memos = [
    {'id': 3, 'content': '세 번째 메모', 'created_at': datetime.datetime(2026, 10, 29, 11, 5)},
    {'id': 2, 'content': '두 번째 메모', 'created_at': datetime.datetime(2026, 10, 29, 10, 50)},
    {'id': 1, 'content': '첫 메모',      'created_at': datetime.datetime(2026, 10, 29, 10, 30)},
]
	'''


@app.route('/add', methods=['POST'])
def add():
    """메모 등록"""
    content = request.form['content'].strip()
    if content:  # 빈 내용은 저장하지 않음
        conn = get_conn()
        try:
            with conn.cursor() as cur:
                cur.execute('INSERT INTO memo (content) VALUES (%s)', (content,))
            conn.commit()
        finally:
            conn.close()
    return redirect(url_for('index'))


@app.route('/edit/<int:memo_id>', methods=['GET', 'POST'])
def edit(memo_id):
    """메모 수정 (GET: 수정 폼, POST: 저장)"""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            if request.method == 'POST':
                content = request.form['content'].strip()
                if content:
                    cur.execute('UPDATE memo SET content = %s WHERE id = %s', (content, memo_id))
                    conn.commit()
                return redirect(url_for('index'))

            cur.execute('SELECT id, content, created_at FROM memo WHERE id = %s', (memo_id,))
            memo = cur.fetchone()
    finally:
        conn.close()

    if memo is None:  # 없는 번호로 접근한 경우
        return redirect(url_for('index'))
    return render_template('edit.html', memo=memo)


@app.route('/delete/<int:memo_id>', methods=['POST'])
def delete(memo_id):
    """메모 삭제"""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute('DELETE FROM memo WHERE id = %s', (memo_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
