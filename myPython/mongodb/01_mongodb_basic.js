/*01_mongodb_basic.js*/

//Database 리스트 확인
show dbs

/*1.기본 명령어*/
//DB 제거: db.dropDatabase()
use funcoding //Database 생성 및 사용: collection이 하나라도 있어야지 보여짐.

//"", '': 둘다 문자열
db.createCollection('user')

//capped: 고정 크기  컬렉션, size: 최대크기 제한(덮어쓰기), max: 문서 5000개 설정
db.createCollection('log', {capped: true, size: 5242880, max: 5000})

//컬렉션 이름 변경: 명령어는 대소문자 구분
db.log.renameCollection('log2');

/*2.Document 입력: insertOne, insertMany*/

db.users.insertOne({
    subject: 'coding',
    author: 'funcoding',
    views: 50
})

//select
db.users.find({})

db.users.insertMany([
        { subject: "coffee", author: "xyz", views: 50 },
        { subject: "Coffee Shopping", author: "efg", views: 5 },
        { subject: "Baking a cake", author: "abc", views: 90 },
        { subject: "baking", author: "xyz", views: 100 },
        { subject: "Café Con Leche", author: "abc", views: 200 },
        { subject: "Сырники", author: "jkl", views: 80 },
        { subject: "coffee and cream", author: "efg", views: 10 },
        { subject: "Cafe con Leche", author: "xyz", views: 10 },
        { subject: "coffees", author: "xyz", views: 10 },
        { subject: "coffee1", author: "xyz", views: 10 }
    
])

//컬렉션 영구 삭제
db.users.drop()

//연습문제
//1.users Collection 생성 (Capped Collection, size는 100000 으로 생성)
db.createCollection('users', {capped: true, size: 1000000, max: 5000})

//컬렉션 입력할때 구조는 결정
db.users.insertMany([
    {name: 'David', age: 45, address: '서울'},
    { name: "DaveLee", age: 25, address: "경기도" },
    { name: "Andy", age: 20, hobby: '골프',  address: "경기도" },
    { name: "Kate", age: 35, address: "수원시" },
    { name: 'Brown', age: 8}
])

db.users.find({})

/*3.Document 읽기(검색) 문법*/
db.users.find(
    {age: {$gt: 18}},//where
    {name:1, address:1} //가져올 document 표시 (_id는 기본) 
)

//select * from users
db.users.find({})

//select _id, name, address from users
db.users.find(
    {},
    {name:1, address:1}
)

//select * from users where address = '서울'
db.users.find(
    {address: '서울'}
)

//2. users Collection 에서 name 이 DaveLee 인 Document의 name, age, address, _id 출력
db.users.find(
    {name: 'DaveLee'},
    //_id는 무조건 제일 앞에 리턴
    {/*_id: 0, */ name:1, address:1, age:1}
)

//3. users Collection 에서 name이 Kate 인 Document의 name, age, address 출력
db.users.find(
    {name: 'Kate'},
    {_id: 0 , name: 1, age: 1, address: 1}
)

//비교문법: $eq, $gt, $gte, $lt, $lte, $ne, $in, $nin -> where age in (10 ,20, 30)
//select * from users where age > 25
db.users.find(
    {age: {$gt: 25}},
) 

//select * from users where age < 25
db.users.find(
    {age: {$lt: 25}}
)

//select * from users where age in (35, 45)
db.users.find(
    {age: {$in: [35, 45]}}
)

//논리 연산 문법: $or, $and, $not
//select * from users where address = '서울' and age = 45
db.users.find(
    {address: '서울', age: 45} //자동 and 연산
)

db.users.find(
    {$and: [{address: '서울'}, {age: 45}]}
)

//select * from users where address = '경기도' or age = 45
db.users.find(
    {$or: [{address: '경기도'}, {age: 45}]}
)

//select * from users where age != 45
db.users.find(
    {age: {$not: {$eq: 45}}}
)

db.users.find(
    {age: {$ne: 45}}
)

//4.users Collection 에서 name이 Brown이거나, age가 35인 Document 의 모든 필드 출력
db.users.find(
    {$or: [{name: 'Brown'}, {age: 45}]}
)

//5.users Collection 에서 name이 Brown이 아니고, age 가 45가 아닌 모든 필드 출력
db.users.find(
    {name: {$ne: 'Brown'}, age: {$ne: 45}}
)

db.users.find(
    {$and: [
            {name: {$ne: 'Brown'}},
            {age: {$ne: 45}}
        ]}
)

//정규 표현식을 이용한 검색($regex)
//select * from users where name like '%Lee%'
db.users.find(
    {name: {$regex: /Lee/}}
)

db.users.find(
    {name:  /Lee/}
)

//select * from users where name like 'Da%'
db.users.find(
    {name: {$regex: /^Da/}}
)

db.users.find(
    {name: /^Da/}
)

//정렬(sort)
//select * from users where address = '경기도' order by age asc
db.users.find(
    {address: '경기도'}
).sort({age: 1})//내림차순: -1


//select * from users where address != '경기도' order by age, address desc
db.users.find(
    {address: {$ne: '경기도'}}
).sort({age: 1, address: -1})

//문서(레코드)의 개수
db.users.find({}).count() 

db.users.count()

//필드 존재 여부의 리턴
db.users.find(
    {address: {$exists: true}}
)

//개수 리턴
db.users.find(
    {address: {$exists: true}}
).count()

//중복제거(distinct: 뚜럿한, 분명한)
db.users.distinct('address')

//문서를 1 or n개 가져오기
db.users.findOne()

db.users.find({}).limit(2)

//Collection의 생성문은 따로 존재하지 않는다.
db.users.insertMany(
    [
        {name: '유진', age: 25, hobbies: ['독서', '영화', '요리']},
        {name: '동현', age: 30, hobbies: ['축구', '음악', '영화']},
        {name: '혜진', age: 35, hobbies: ['요리', '여행', '독서']},
    ]
)

db.users.find(
    {}
)

//배열 필드가 주어진 모든 값을 포함하는 문서 찾기 (and 연산)
db.users.find(
    {hobbies: {$all: ['축구', '음악']}}
)

//배열 필드가 주어진 값에 하나만 일치하는 문서 찾기 (or 연산)
db.users.find(
    {hobbies: {$in: ['축구', '요리']}}
)

//여러 값 중에 어떤 것도 일치하지 않는 문서 찾자 ($nin)
db.users.find(
    {hobbies: {$nin: ['축구', '요리']}}
)

/*4. Document 수정 문법*/
//UPDATE users SET address = '서울' WHERE age > 25;
db.users.updateMany(
    {age: {$gt: 25}},
    {$set: {address: '서울'}}
)

//update users set age = age + 3 where address = '서울'
db.users.updateMany(
    {address: '서울'},
    {$inc: {age: 3}} 
)

//6. age 가 40 보다 큰 Document 의 address 를 수원시로 변환하기.
db.users.updateMany(
    {age: {$gt: 40}},
    {$set: {address: '수원시'}}
)

//특정 필드 업데이트 하기
//이름이 '유진'인 문서에서 'age' 필드를 26으로 업데이트하는 명령
//updateOne: 조건에 맞는 문서가 여러개 있어도 하나만 수정됨. 어떤 문서가 선택되는것은 보장 안됨.
db.users.updateOne(
    {name: '유진'},
    {$set: {age: 26}}
)

db.users.find(
    {name: '유진'}
)

//여러개 필드를 업데이트 하기
db.users.find(
    {name: '동현'}
)

db.users.updateOne(
    {name: '동현'},
    {$set: {name: '동현2세', age: 31, hobbies: ['축구', '음악', '독서']}} 
)

db.users.find(
    {name: '동현2세'}
)

//특정 필드를 제거
//MQL
db.users.find({name: '유진'})
db.users.updateOne(
    {name: '유진'},
    {$unset: {age: 1}} //1은 큰의미는 없음. '', true, 0
)

//특정 조건을 만족하는 문서가 없을 경우 새로 추가하기
//이름이 '민준'인 문서가 없을 경우 새로운 문서를 추가하는 명령 (SQL문 없음)
db.users.updateOne(
    {name: '민준'},
    {$set: {name: '민준', age: 22, hobbies: ['음악', '여행']}},
    {upsert: true}
)

//배열에 값 추가하기
db.users.updateOne(
    {name: '유진'},
    {$push: {hobbies: '운동'}}
)

//배열에 값 제거하기
db.users.updateOne(
    {name: '유진'},
    {$pull: {hobbies: '운동'}}
)

/*5. Document 삭제 코드 예제*/
//delete from users where address = '서울'
db.users.deleteMany(
    {address: '서울'}
)

//delete from users
db.users.deleteMany() //매우조심

//age가 30보다 작은 문서 삭제하기
db.users.deleteMany(
    {age: {$lt: 30}}
)

//7.users 컬렉션에서 age가 20 미만인 모든 문서를 삭제하세요.
db.users.deleteMany(
    {age: {$lt: 20}}
)





































