# mongodb-2. 조회 심화와 집계(Aggregation) 파이프라인

`sample_mflix`(영화 23,539편) 샘플 DB로 실습했습니다.
코드: [02_mongodb_aggregation.js](../mongodb/02_mongodb_aggregation.js) (셸) · [mongoDB_04.py](../mongodb/mongoDB_04.py) (조회) · [mongoDB_05.py](../mongodb/mongoDB_05.py) (집계 + 연습문제 10개) · [mongoDB_07.py](../mongodb/mongoDB_07.py) (크롤링 데이터로 응용)
교안: `02_mongodb_aggregation.pdf`, `04_mongodb_python_advance.pdf`, `05_mongodb_python_aggregation.pdf`

---

## 1. find vs aggregate

> find: **골라서** 꺼내기
> aggregate: 골라서, **묶고, 계산하고, 모양을 바꿔서** 꺼내기 → 단계(stage)를 배열로 이은 **파이프라인**

```python
pipeline = [
    {'$match':   {'directors': {'$ne': None}}},          # WHERE
    {'$unwind':  '$directors'},                           # 배열을 한 요소씩 펼침
    {'$group':   {'_id': '$directors', 'count': {'$sum': 1}}},   # GROUP BY + COUNT
    {'$sort':    {'count': -1}},                          # ORDER BY count DESC
    {'$limit':   5},                                      # LIMIT 5
]
movies.aggregate(pipeline)     # → 영화를 가장 많이 만든 감독 5명
```

위에서 아래로 **순서대로** 흐릅니다. `$limit`을 `$sort`보다 먼저 쓰면 "아무거나 5개를 정렬"이 되어 결과가 달라집니다.

## 2. 스테이지 정리

| 스테이지 | SQL 대응 | 메모 |
|---|---|---|
| `$match` | WHERE / HAVING | `$group` **뒤에** 쓰면 HAVING (연습문제 9: 25편 이상 감독) |
| `$group` | GROUP BY | `_id`가 묶는 기준(필수). `_id: None`이면 전체를 하나로 |
| `$project` | SELECT 열 | `{'_id': 0, 'country': '$_id'}`처럼 **이름 바꾸기**도 가능 |
| `$sort` / `$limit` / `$skip` | ORDER BY / LIMIT / OFFSET | |
| `$unwind` | (없음) | `genres: ['Action', 'Drama']` → 문서 2개로 펼침 |
| `$lookup` | JOIN | `from, localField, foreignField, as` |
| `$count` | COUNT(*) | 들어온 문서 수 |
| `$facet` | (없음) | 같은 입력으로 여러 집계를 동시에 |

### $group 안의 계산 연산자

`$sum`, `$avg`, `$min`, `$max`, `$first`, `$last`, `$push`(그룹 값을 배열로), `$addToSet`(중복 없는 배열)

```python
# 연도별 평균 평점
{'$group': {'_id': '$year', 'avgRating': {'$avg': '$imdb.rating'}}}
```

`'$imdb.rating'`처럼 **값 자리에 `$필드명`** 을 쓰면 "그 필드의 값"이라는 뜻입니다. 중첩 필드는 점(`.`)으로.

### $unwind가 왜 필요한가

장르별 영화 수를 세려면 `$group: {_id: '$genres'}`를 바로 하면 안 됩니다. `['Action', 'Drama']` **배열 통째로**가 하나의 그룹 키가 되기 때문입니다. `$unwind`로 먼저 펼쳐야 Action 1, Drama 1로 셉니다.

## 3. find 심화 (mongoDB_04.py)

```python
movies.find({'year': {'$lt': 1910}}, {'_id': 0, 'title': 1, 'year': 1})
movies.find({'$or': [{'year': {'$lt': 1900}}, {'year': {'$gt': 2015}}]})
movies.find({'genres': {'$all': ['Action', 'Sci-Fi', 'Drama']}})   # 셋 다 포함
movies.find({}).sort('imdb.rating', 1).skip(3).limit(5)            # 페이지네이션
movies.distinct('genres')
movies.count_documents({'genres': {'$in': ['Action', 'Adventure']}})
```

정규식 두 가지 방법 (결과 같음):

```python
import re
movies.find({'title': re.compile('Star', re.I)})                       # 파이썬 re 객체
movies.find({'title': {'$regex': 'Star', '$options': 'i'}})            # MongoDB 문법
```

## 4. 데이터 정제 — `'2011è'` 사건 (02_mongodb_aggregation.js)

`year` 필드에 `'2011è'` 같은 **문자열**이 섞여 있어 연도별 집계가 이상하게 나왔습니다. 특수문자가 붙은 연도를 숫자로 바꾸는 update를 돌리고, 남은 개수가 0인지 확인했습니다. 실제 데이터는 늘 더럽다 → **집계 전에 타입부터 확인**.

```js
db.movies.updateMany({year: '2011è'}, {$set: {year: 2011}})
db.movies.updateMany({year: '2012è'}, {$set: {year: 2011}})   // ⚠ 복사-붙여넣기 실수: 2012여야 함
```

> **발견한 버그** — 두 번째 줄은 위 줄을 복사하고 값을 안 바꿔서 2012년 영화가 2011년으로 들어갑니다. 에러가 안 나니 알아채기 어렵습니다. 고친 뒤에는 `db.movies.countDocuments({year: 2012})`처럼 **바뀐 결과를 직접 세어 보는 습관**이 필요합니다. (이미 실행했다면 원본 문자열이 사라져 되돌릴 수 없으니, 샘플 DB를 다시 불러와야 합니다.)

## 5. 텍스트 인덱스 (mongoDB_07.py)

```python
collection.create_index([('product', 'text')])          # 텍스트 인덱스 생성
collection.find({'$text': {'$search': '누빔'}})            # 단어 검색
```

`$regex`는 전체를 훑지만, `$text`는 인덱스를 써서 단어 단위로 빠르게 찾습니다. 단, 단어 단위라 "누빔"이 "누빔패드"의 일부일 때는 못 찾을 수 있습니다.

---

## 연습문제 패턴 모음 (mongoDB_05.py)

| 질문 | 파이프라인 |
|---|---|
| 전체 영화 수 | `count_documents({})` |
| 평균 상영 시간 | `$group: {_id: None, avgLen: {$avg: '$runtime'}}` |
| 장르별 영화 수 | `$unwind genres → $group → $sort` |
| 상위 5개 국가 | `$unwind countries → $group → $sort -1 → $limit 5 → $project` |
| 25편 이상 감독 | `$unwind → $group → $match count >= 25` (HAVING) |
| 1000표 이상 중 평점 Top5 | `$match imdb.votes >= 1000 → $sort imdb.rating -1 → $limit 5` |

> 집계 결과는 Cursor라 `[0]`로 바로 못 꺼냅니다. 한 줄만 필요하면 `list(movies.aggregate(...))[0]`.
