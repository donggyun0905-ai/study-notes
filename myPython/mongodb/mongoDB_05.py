# mongoDB_05.py

from pymongo import MongoClient

# MongoDB 연결
client = MongoClient("mongodb://localhost:27017")

db = client['sample_mflix']

movies = db['movies']

pipline = [{'$match': {'genres': 'Action'}}, {'$limit': 5}]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass

pipline = [{'$group': {'_id': '$directors', 'count': {'$sum': 1}}}, {'$limit': 5}]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass

pipline = [{'$sort': {'title': 1}}, {'$limit': 100}]
for movie in movies.aggregate(pipline):
    # print(movie['title'])
    pass


#$project의 출력 순서는 MQL문 아니고 원본 문서의 순서 출력
pipline = [{'$project': {'_id': 0, 'title': 1, 'genres': 1}},{'$limit': 5}]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass


pipline = [{'$unwind': '$genres'}, {'$project': {'_id': 0, 'title': 1, 'genres': 1}}, {'$limit': 5}]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass

pipline = [{'$match': {'directors': {'$ne': None}}},
               {'$unwind': '$directors'},
               {'$group': {'_id': '$directors', 'count': {'$sum': 1}}},
               {'$sort': {'count': -1}},
               {'$limit': 5}
               ]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass

# $group과 $avg: 이 예제에서는 감독별로 영화를 그룹화하고, 각 그룹의 영화 평점 평균을 계산
pipline = [{'$group': {'_id': '$directors', 'avgRating': {'$avg': '$imdb.rating'}}},
               {'$limit': 5}
              ]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass


# 1. movies 컬렉션에 있는 영화의 수를 계산하세요.
movies_count = movies.count_documents({})
# print(movies_count) # 23539

# 2. 영화 평균 상영 시간 길이를 찾으세요.
avg_runtime = list(movies.aggregate([{'$group': {'_id': None, 'avgLen': {'$avg': '$runtime'}}}]))[0]
# print(avg_runtime)

for avg_runtime in movies.aggregate([{'$group': {'_id': None, 'avgLen': {'$avg': '$runtime'}}}]):
    # print(avg_runtime)
    pass

# 3.각 장르에 대한 영화 수를 계산하세요. (오름차순 추가)
pipline = [{'$unwind': '$genres'},
               {'$group': {'_id': '$genres', 'movie_count': {'$sum': 1}}},
              {'$sort': {'movie_count': 1}},
              ]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass

# 4.2000년 이후에 개봉한 영화를 제목으로 정렬하여 나열하세요. (5개 추가)
post_2000_movies = movies.find({'year': {'$gte': 2000}}).sort('title', -1).limit(5)
for movie in post_2000_movies:
    # print(movie)
    pass

pipline = [{'$match': {'year': {'$gte': 2000}}},
               {'$sort': {'title': 1}},
               {'$limit': 5},
               {'$project': {'_id': 0, 'title': 1, 'year': 1}},
              ]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass

# 5.가장 많은 영화를 제작하는 상위 5개 국가를 찾으세요.
pipline = [{'$unwind': '$countries'},
               {'$group': {'_id': '$countries', 'count': {'$sum': 1}}},
               {'$sort': {'count': -1}},
               {'$limit': 5},
               {'$project': {'_id': 0, 'country': '$_id', 'count': 1}},
               ]
for movie in movies.aggregate(pipline):
    # print(movie)
    pass

# 6.2000년 이후 영화의 연도별 평균 IMDB 평점을 찾으세요.
pipline = [{'$match': {'year': {'$gte': 2000}}},
               {'$group': {'_id': '$year', 'avgRating': {'$avg': '$imdb.rating'}}},
              ]
for movie in movies.aggregate(pipline):
    # print('년도: ', movie['_id'], ', 평균평점: ', str(movie['avgRating']))
    pass

# 7.'Star'라는 단어가 포함된 영화의 제목을 가져오세요. (re, aggregate, find 세개 다 만듬)
import re #표준라이브러리에 있는 re 모듈 가져옴
regex = re.compile('Star', re.I)
star_movies = list(movies.aggregate([
    {'$match': {'title': {'$regex': regex}}},
    {'$project': {'_id': 0, 'title': 1}},
]))

# print(len(star_movies)) # 142
for movie in star_movies:
    # print(movie['title'])
    pass

star_movies = list(movies.aggregate([
{'$match': {'title': {'$regex': 'Star', '$options': 'i'}}},
    {'$project': {'_id': 0, 'title': 1}},
]))
for movie in star_movies:
    # print(movie['title'])
    pass

star_movies = movies.find(
    {'title': {'$regex': 'Star', '$options': 'i'}},
    {'title': 1, '_id': 0}
)
for movie in star_movies:
    # print(movie['title'])
    pass

# 8.사용 가능한 모든 고유 언어(languages : 중복제거)를 나열하세요.
distinct_languages = movies.distinct('languages')
# print(distinct_languages)
# print(len(distinct_languages)) # 234

# 9.각각의 감독이 제작한 영화 수가 25개 이상인 감독들을 찾으세요.
director_counts = list(movies.aggregate([
    {'$unwind': '$directors'},
    {'$group': {'_id': '$directors', 'count': {'$sum': 1}}},
    {'$match': {'count': {'$gte': 25}}},
    {'$project': {'_id': 0, '감독': '$_id', 'count': 1}},
    {'$sort': {'count': -1}},
]))
for movie in director_counts:
    # print(movie)
    pass

# 10.관람객 평점을 기준으로 상위 5개의 영화를 찾으세요. (1000표 이상의 영화에 한함)
pipline = [{'$match': {'imdb.votes': {'$gte': 1000}}},
               {'$sort': {'imdb.rating': -1}},
               {'$project': {'_id': 0, 'title': 1, 'rating': '$imdb.rating'}},
               {'$limit': 5}
]
for movie in movies.aggregate(pipline):
    print(movie)

top_rates_movies = movies.find({'imdb.votes': {'$gte': 1000}}).sort('imdb.rating', -1).limit(5)
for movie in top_rates_movies:
    print('영화제목 : ', movie['title'], ', 평점 : ', movie['imdb']['rating'])















