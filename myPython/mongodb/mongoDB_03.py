# mongoDB_03.py
import pymongo
from pymongo import MongoClient

# python -m pip install -U pip (26.0.1 -> 26.2.2)
# pip install pymongo

# MongoDB 연결
# client = pymongo.MongoClient("mongodb://username:password@localhost:27017/")
client = pymongo.MongoClient("mongodb://localhost:27017/")

db = client['funcoding']
users = db['users']
data = {'name':'John2', 'age': 35}
#MQL: db.users.insertOne({})
# result = users.insert_one(data)
# print('result: %s' %result)
# print('Inserted ID: %s' %result.inserted_id)

collections = db.list_collection_names()
for collection in collections:
    # print('### ' + collection)
    pass

# 여러 문서 삽입
data =  [
    {"name": "Alice", "age": 25},
    {"name": "Bob", "age": 35},
    {"name": "Charlie", "age": 40}
]
# result = users.insert_many(data)
# print('Inserted ID: ' , result.inserted_ids)

# 단일 문서 조회
document = users.find_one({'name': 'John'})
# print(document)

# 문서 조회
documents = users.find()
print('find: ', type(documents)) # pymongo.synchronous.cursor.Cursor
for document in documents:
    # print(document)
    pass

# 단일 문서 수정
filter = {'name':'John'}
update = {'$set': {'age': 35}}
# result = users.update_one(filter, update)
# print('Modified Count: ', result.modified_count)

# 여러 문서 수정
filter = {'age': {'$gt': 32}}
update = {'$set': {'is_available': True}}
# result = users.update_many(filter, update)
# print('Modified Count: ', result.modified_count)

# 단일 문서 삭제
filter = {'name': 'John'}
result = users.delete_one(filter)
print('Deleted Count: ', result.deleted_count)

# 여러 문서 삭제
filter = {'age': {'$gt': 34}}
result = users.delete_many(filter)
print('Deleted Count: ', result.deleted_count)

# with: 자동 close
with MongoClient("mongodb://localhost:27017/") as client:
    pass



