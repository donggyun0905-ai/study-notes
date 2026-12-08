# mongoDB_07.py

# python -m pip install --upgrade pip
# pip install BeautifulSoup4
# pip install requests
from pymongo import MongoClient
import requests
from bs4 import BeautifulSoup as bs

client = MongoClient("mongodb://localhost:27017")
db = client['test'] # Studio 3T에서 database 'test' 생성
collection = db['daveshop'] # collection daveshop 생성

# 1.크롤링 + MongoDB 저장
# https://davelee-fun.github.io
# C:\Python\crawling1\ex5.py 파일 참고
# category, product 필드를 다음과 같은 값으로 daveshop 컬렉션에 저장
# category: 매트리스커버
# product: 보드래 퍼펙트 누빔 매트리스커버, 베이지핑크
'''
url = 'https://davelee-fun.github.io/'
for page_num in range(10):
    try:
        if page_num == 0:
            res = requests.get(url)
        else:
            res = requests.get(url+'/page'+str(page_num+1)) #.../page2
        soup = bs(res.content, 'html.parser')
        data = soup.select('div.card-body') # div 태그 안에 class가 card-body안에 태그 전체 리턴
        for item in data:
            category = item.select_one('h2.card-title').text.replace('관련 상품 추천','').strip()
            product = item.select_one('h4.card-text').text.replace('상품명:','').strip()
            # print(category, ' : ', product)
            shop_data = dict() # 딕셔너리 생성자 호출
            shop_data['category'] = category
            shop_data['product'] = product
            collection.insert_one(shop_data)
    except:
        break
print('DB 저장 END~') 
'''

# 2. MongoDB 데이터 읽기
documents = collection.find({})
for document in documents:
    # print(document)
    pass

# 연습문제
# 1.'category' 필드에 있는 모든 카테고리 종류를 조회하세요.
categories = collection.distinct('category')
# print('category: ' , categories)

# 2.모든 상품(product)을 조회하세요.
for item in collection.find({}, {'_id': 0, 'product': 1}):
    # print(item['product'])
    pass

# 3.'매트리스커버' 카테고리의 모든 상품을 조회하세요.
for item in collection.find({'category': '매트리스커버'}, {'_id': 0, 'product': 1, 'category': 1}):
    # print(item['category'], ' : ',  item['product'])
    pass

pipeline = [{'$match': {'category': '매트리스커버'}},
                {'$project': {'_id': 0, 'product': 1, 'category': 1}}
               ]
for item in collection.aggregate(pipeline):
    # print(item['category'], ' : ', item['product'])
    pass

# 4.각 카테고리별 상품 수를 조회하세요. 이를 위해 MongoDB의 aggregation 기능을 사용하세요.
pipeline = [{'$group': {'_id': '$category', 'count': {'$sum': 1}}},
                 {'$project': {'_id': 0, 'category': '$_id', 'count': 1}}
]
for item in collection.aggregate(pipeline):
    # print(item['category'], item['count'])
    pass

# 5.상품명(product)에 '핑크'가 포함된 모든 상품을 조회하세요.
for item in collection.find({'product': {'$regex': '핑크'}},
                                              {'_id': 0, 'product': 1}):
    # print(item)
    pass

# 6.'매트리스커버' 카테고리의 상품 중, 상품명에 '차콜'이 포함된 상품을 조회하세요.
for item in collection.find({'category': '매트리스커버', 'product': {'$regex': '.*차콜.*'}},
                                              {'_id': 0, 'product': 1, 'category': 1}):
    # print(item)
    pass

# 7.'product' 필드에 대한 텍스트 인덱스를 생성하세요.
collection.create_index([('product', 'text')])
indexes = collection.index_information()
for index_name, index_info in indexes.items():
    # print(f'index_name : {index_name}')
    # print(f'index_info : {index_info}')
    pass

# 8.'product' 필드에서 '누빔'이라는 단어를 포함하는 모든 문서를 텍스트 검색을 이용해 찾으세요.
for item in collection.find({'$text': {'$search': '누빔'}},
                            {'_id': 0, 'product': 1}):
    # print(item)
    pass

pipeline = [{'$match': {'$text': {'$search': '누빔'}}},
                {'$project': {'_id': 0, 'product': 1}}
            ]
for item in collection.aggregate(pipeline):
    print(item)






