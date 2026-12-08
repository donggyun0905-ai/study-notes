# mongodb-1. MongoDB 기본 — 셸 명령(MQL)과 pymongo CRUD

코드: [mongodb/01_mongodb_basic.js](../mongodb/01_mongodb_basic.js) (MongoDB 셸 · Studio 3T/Compass에서 실행) · [mongodb/mongoDB_03.py](../mongodb/mongoDB_03.py) (파이썬)
교안: `01_mongodb_basic.pdf`, `03_mongodb_python_basic.pdf`

---

## 1. RDB(MySQL·Oracle)와 용어 대응

| RDB | MongoDB | 비고 |
|---|---|---|
| Database | Database | `use funcoding` — 없으면 만들어짐. 컬렉션이 하나라도 있어야 `show dbs`에 보임 |
| Table | **Collection** | `CREATE TABLE`이 따로 없음. 처음 insert할 때 생김 |
| Row | **Document** | JSON 모양 `{name: 'John', age: 35}` |
| Column | Field | 문서마다 필드가 달라도 됨 (스키마 자유) |
| PK | `_id` | 자동 생성(ObjectId), 조회 결과 맨 앞에 항상 나옴 |

**고정 크기 컬렉션(capped)** — `db.createCollection('log', {capped: true, size: 5242880, max: 5000})`. 크기를 넘으면 오래된 문서부터 덮어씀. 로그용.

## 2. SQL ↔ MQL 대응표 (01_mongodb_basic.js 주석 정리)

| SQL | MQL |
|---|---|
| `SELECT * FROM users` | `db.users.find({})` |
| `SELECT name, address FROM users` | `db.users.find({}, {name: 1, address: 1})` |
| `WHERE address = '서울'` | `find({address: '서울'})` |
| `WHERE age > 25` | `find({age: {$gt: 25}})` |
| `WHERE age IN (35, 45)` | `find({age: {$in: [35, 45]}})` |
| `WHERE a = 1 AND b = 2` | `find({a: 1, b: 2})` (쉼표 = AND) |
| `WHERE a = 1 OR b = 2` | `find({$or: [{a: 1}, {b: 2}]})` |
| `WHERE name LIKE '%Lee%'` | `find({name: {$regex: 'Lee'}})` |
| `WHERE name LIKE 'Da%'` | `find({name: /^Da/})` |
| `ORDER BY age ASC, address DESC` | `.sort({age: 1, address: -1})` |
| `LIMIT 2` | `.limit(2)` |
| `SELECT COUNT(*)` | `countDocuments({})` |
| `SELECT DISTINCT address` | `db.users.distinct('address')` |
| `UPDATE users SET address='서울' WHERE age > 25` | `updateMany({age: {$gt: 25}}, {$set: {address: '서울'}})` |
| `SET age = age + 3` | `{$inc: {age: 3}}` |
| `DELETE FROM users WHERE address = '서울'` | `deleteMany({address: '서울'})` |

비교 연산자: `$eq $ne $gt $gte $lt $lte $in $nin` / 논리: `$or $and $not`

### 배열 필드 (SQL에 없는 것)

```js
find({hobbies: {$all: ['축구', '음악']}})   // 둘 다 가진 문서 (AND)
find({hobbies: {$in:  ['축구', '음악']}})   // 하나라도 (OR)
updateOne({name: '유진'}, {$push: {hobbies: '운동'}})   // 배열에 추가
updateOne({name: '유진'}, {$pull: {hobbies: '운동'}})   // 배열에서 제거
```

### 필드 지우기 · 없으면 만들기

```js
updateOne({name: '유진'}, {$unset: {age: 1}})                       // age 필드 자체를 삭제
updateOne({name: '민준'}, {$set: {age: 30}}, {upsert: true})       // 없으면 새로 insert
find({address: {$exists: true}})                                   // address 필드가 있는 문서
```

> **`deleteMany({})`는 전체 삭제**입니다. SQL `DELETE FROM users`처럼 조건 없는 삭제를 막아 주는 장치가 없으니 조심.
> `updateOne`은 조건에 맞는 문서가 여러 개여도 **하나만**, 어느 것이 선택될지 보장되지 않습니다.

## 3. 파이썬에서 — pymongo (mongoDB_03.py)

```python
from pymongo import MongoClient
client = MongoClient("mongodb://localhost:27017/")
db = client['funcoding']
users = db['users']                       # db.users 와 같음
```

| MQL (camelCase) | pymongo (snake_case) | 결과에서 꺼낼 값 |
|---|---|---|
| `insertOne` | `insert_one(dict)` | `result.inserted_id` |
| `insertMany` | `insert_many([dict, ...])` | `result.inserted_ids` |
| `findOne` | `find_one(filter)` | dict 또는 `None` |
| `find` | `find(filter, projection)` | **Cursor** (for문으로 돌림) |
| `updateOne/Many` | `update_one / update_many(filter, update)` | `result.modified_count` |
| `deleteOne/Many` | `delete_one / delete_many(filter)` | `result.deleted_count` |
| `countDocuments` | `count_documents(filter)` | int |

**연산자는 문자열로 따옴표를 쳐야 합니다** — JS는 `{$gt: 32}`, 파이썬은 `{'$gt': 32}`. 파이썬 dict 키는 문자열이기 때문입니다.

```python
users.update_many({'age': {'$gt': 32}}, {'$set': {'is_available': True}})
```

`find()`가 돌려주는 Cursor는 **한 번 다 돌면 끝**입니다. 두 번 쓰려면 `list(cursor)`로 받아 두세요.

```python
with MongoClient("mongodb://localhost:27017/") as client:   # with: 블록 끝나면 자동 close
    ...
```

---

## 이럴 땐 이렇게

| 상황 | 코드 |
|---|---|
| `_id` 빼고 몇 필드만 | `find({}, {'_id': 0, 'title': 1})` |
| 있으면 수정, 없으면 추가 | `update_one(f, {'$set': {...}}, upsert=True)` |
| 숫자 필드 +1 | `{'$inc': {'views': 1}}` |
| 배열에 값 넣기/빼기 | `$push` / `$pull` |
| 대소문자 무시 검색 | `{'title': {'$regex': 'star', '$options': 'i'}}` |
