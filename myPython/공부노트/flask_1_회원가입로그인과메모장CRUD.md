# flask-1. Flask + MySQL — 회원가입/로그인, 메모장 CRUD

JSP로 했던 것(회원가입, 게시판 CRUD)을 파이썬 Flask로 다시 만든 실습입니다. JSP와 비교하면 빨리 이해됩니다.
코드: [flask/memberFlask](../flask/memberFlask/) · [flask/noteFlask](../flask/noteFlask/)
교안: `Flask_Django_소개_교안.pdf`, `Flask_MySQL_회원가입_로그인_교안.pdf`, `Flask_MySQL_메모장_CRUD_교안.pdf`

---

## 1. JSP ↔ Flask 대응

| JSP (myJSP) | Flask |
|---|---|
| Tomcat이 실행 | `python app.py` → 내장 개발 서버 (기본 포트 5000) |
| `login.jsp`, `loginProc.jsp` 두 파일 | 함수 하나 `@app.route('/login', methods=['GET','POST'])` 안에서 GET/POST 분기 |
| `request.getParameter("id")` | `request.form['id']` (POST) / `request.args.get('id')` (GET) |
| `session.setAttribute("idKey", id)` | `session['id'] = user['id']` |
| `response.sendRedirect("login.jsp")` | `return redirect(url_for('login'))` |
| `<%= name %>` | 템플릿(Jinja2) `{{ name }}` → `render_template('index.html', name=...)` |
| `DBConnectionMgr` + `PreparedStatement ?` | `pymysql.connect(**DB_CONFIG)` + `%s` 자리표시자 |

## 2. 프로젝트 구조

```
memberFlask/
├── app.py              # 라우트(URL ↔ 함수) 전부
├── schema.sql          # DB · 테이블 생성 (먼저 MySQL에서 실행)
├── requirements.txt    # flask, pymysql
└── templates/          # render_template이 찾는 폴더 (이름 고정!)
    ├── index.html  login.html  signup.html
```

`templates` 폴더 이름을 바꾸면 `TemplateNotFound` 에러가 납니다.

## 3. DB 연결 패턴 — 두 앱 공통

```python
DB_CONFIG = {
    'host': 'localhost', 'port': 3306, 'user': 'root', 'password': '1234',
    'db': 'mydb', 'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor,   # 결과를 dict로 → user['name']
}

conn = pymysql.connect(**DB_CONFIG)    # ** : dict를 키워드 인자로 풀어서 전달
try:
    with conn.cursor() as cur:         # with 블록이 끝나면 cur.close() 자동
        cur.execute('INSERT INTO memo (content) VALUES (%s)', (content,))
    conn.commit()                      # pymysql은 기본 autocommit 꺼짐 → commit 필수
finally:
    conn.close()                       # 에러가 나도 연결은 반드시 닫음
```

- **`%s`는 문자열 포맷이 아니라 SQL 자리표시자**입니다. 값은 반드시 두 번째 인자로 넘깁니다 → SQL 인젝션 방지 (JSP의 `PreparedStatement ?`와 같은 역할)
- 값이 하나여도 튜플: `(content,)` — 쉼표가 없으면 그냥 괄호 친 문자열이 됩니다
- `commit()`을 빼먹으면 에러 없이 **저장만 안 됩니다** (가장 흔한 실수)

## 4. memberFlask — 회원가입/로그인

```python
from werkzeug.security import generate_password_hash, check_password_hash

# 가입: 비밀번호를 해시로 저장
cur.execute('INSERT member (id, pwd, name, age) VALUES (%s, %s, %s, %s)',
            (user_id, generate_password_hash(pwd), name, age))

# 로그인: 저장된 해시와 입력값 비교
if user and check_password_hash(user['pwd'], pwd):
    session['id'] = user['id']
```

- 비밀번호 원문을 DB에 넣지 않습니다. `schema.sql`의 `pwd VARCHAR(255)`는 해시 길이를 위한 것
- 해시는 되돌릴 수 없으니 "같은지"만 `check_password_hash`로 확인
- `app.secret_key` — Flask 세션은 **쿠키에 서명해서** 브라우저에 저장합니다. 서명 키가 없으면 세션을 쓸 수 없습니다 (JSP 세션은 서버 메모리, Flask 기본 세션은 서명된 쿠키 — 차이점)
- 아이디 중복 확인을 INSERT 전에 SELECT로 먼저

## 5. noteFlask — 메모장 CRUD

| 기능 | URL | 메소드 | SQL |
|---|---|---|---|
| 목록 | `/` | GET | `SELECT ... ORDER BY id DESC` |
| 등록 | `/add` | POST | `INSERT INTO memo (content) VALUES (%s)` |
| 수정 폼/저장 | `/edit/<int:memo_id>` | GET / POST | `SELECT` / `UPDATE ... WHERE id = %s` |
| 삭제 | `/delete/<int:memo_id>` | POST | `DELETE ... WHERE id = %s` |

```python
@app.route('/edit/<int:memo_id>', methods=['GET', 'POST'])
def edit(memo_id):          # URL의 숫자가 int로 변환되어 인자로 들어옴
```

`<int:memo_id>` — URL 경로 일부를 변수로 받습니다. JSP의 `read.jsp?num=3` 대신 `/edit/3`. 숫자가 아니면 Flask가 알아서 404.

- 삭제를 **POST**로 받는 이유: GET 링크로 삭제하면 브라우저 미리 불러오기나 검색 로봇이 눌러도 지워집니다
- 등록·수정·삭제 뒤에는 `redirect` → 새로고침해도 POST가 다시 안 날아감 (PRG 패턴)
- 빈 내용은 `.strip()` 후 저장하지 않음, 없는 번호로 접근하면 목록으로

## 6. 기타

- [flask/tblMember2.sql](../flask/tblMember2.sql) — 같은 시기 MySQL 실습용 테이블 생성문 (원래 이름 `table.sql`)

---

## 이럴 땐 이렇게 — Flask 라우트 템플릿

```python
@app.route('/xxx', methods=['GET', 'POST'])
def xxx():
    if request.method == 'GET':
        return render_template('xxx.html')
    value = request.form['name']
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute('INSERT INTO t (c) VALUES (%s)', (value,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for('index'))
```
