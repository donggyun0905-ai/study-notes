# mongoDB_04.py

from pymongo import MongoClient

# MongoDB 연결
client = MongoClient("mongodb://localhost:27017")

db = client['sample_mflix']
collections = db.list_collection_names()
# print(collections)

movies = db['movies']

for movie in movies.find({'year': 1923}, {'_id': 0, 'title': 1, 'year': 1}):
    # print(movie, movie['title'])
    pass

for movie in movies.find({'year': {'$lt': 1910}}, {'_id':0 , 'title': 1, 'year': 1}):
    # print(movie)
    pass

# 1900년보다 작거나 2015년도보다 큰 영화 필터링
filter_movies = movies.find({'$or': [{'year': {'$lt': 1900}},
                                     {'year': {'$gt': 2015}}]},
                                     {'_id': 0, 'title': 1, 'year': 1})
for movie in filter_movies:
    # print(movie)
    pass

# genres가 Action, Sci-Fi, Drama : $in(or 연산자 포함) ,$all(and 연산자 포함)
for movie in movies.find({'genres': {'$all': ['Action', 'Sci-Fi', 'Drama']}},
                         {'_id': 0, 'title': 1, 'year': 1, 'genres': 1}):
    # print(movie)
    pass


# imdb.rating 오름차순 정렬, 상위 3개의 문서 건너뛰고 다음 문서 5개 리턴
# title, year, imdb.rating 필드 리턴
for movie in (movies.find({},
                         {'_id': 0, 'title': 1, 'year': 1, 'imdb.rating': 1})
                            .sort('imdb.rating', 1).skip(3).limit(5)):
    # print(movie)
    pass

# 정규표현식 모듈
import re

regex = re.compile('Star', re.I) # 'Star'를 대소문자를 구분하지 않은 검색
for movie in movies.find({'title': regex},{'_id': 0, 'title':1}).limit(5):
    # print(movie)
    pass

# '$options':'i': 대소문자 구분없는 조건
for movie in movies.find({'title': {'$regex': 'Star', '$options':'i'}},{'_id': 0, 'title':1}).limit(5):
    # print(movie['title'])
    pass

# genres의 모든 값을 중복제거하고 리턴
distinct_genres = movies.distinct('genres')
# print(distinct_genres)
# print(len(distinct_genres))

# exists 연산자
for movie in movies.find({'writers' : {'$exists': True}},{'_id': 0, 'title': 1, 'writers': 1}).limit(5):
    # print(movie)
    pass

# genres가 'Action', 'Adventure' 문서의 개수 ($in)
count = movies.count_documents({'genres': {'$in': ['Action', 'Adventure']}})
print(count)









