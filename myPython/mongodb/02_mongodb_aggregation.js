
/*02_mongodb_aggregation.js*/

db.movies.count() //23539
db.comments.count() //50304

/*
<movies collection>

_id : 각 영화의 고유 식별자
title : 영화의 제목
plot : 영화의 줄거리
genres : 영화의 장르 (예: 액션, 코미디 등) - 배열
runtime : 영화의 상영 시간 (분 단위)
cast : 영화 출연 배우 - 배열
directors : 영화 감독 - 배열
year : 영화가 개봉한 년도
countries: 영화를 만든 나라 - 배열

<comments collection>

_id : 각 댓글의 고유 식별자
name : 댓글을 남긴 사용자의 이름
email : 댓글을 남긴 사용자의 이메일
movie_id : 댓글이 남겨진 영화의 식별자
text : 댓글의 내용
date : 댓글이 작성된 날짜
*/

//find: 골라서 꺼내기
//aggregation(집계): 골라서, 묶고, 계산하고, 모양을 변경해서 꺼내기 <- Pipeline

//$match: 지정된 조건에 문서를 필터링

db.movies.aggregate([
    {$match: {year: 1995}}
])

db.movies.aggregate([
    {$match: {year: 1995}},
    {$count: 'totalMovies'}
])

//스테이지(stage): 파이프라인 배열의 각 요소에 사용되는 기능
//$group (group by)
//_id: 필수 필드이며, 그룹화화는 기준이 되는 필드
//commentCount: 결과를 담는 필드(수정가능)
db.comments.aggregate([
    {
        $group: {
          _id: '$movie_id',
          commentCount: {$sum: 1} 
      }        
    },
    {
        $sort: {commentCount: -1} //내림차순 정렬
    }
])

//연도별로 상영된 영화수 개수를 리턴
db.movies.aggregate([
    {
        $group: {
            _id: '$year',
            openMovies: {$sum: 1}
        }
    },
    {
        $sort: {openMovies: -1}
    }    
])


//연도별로 러닝타임(runtime)의 평균을 리턴. 가장 높은 타임으로 정렬
//$avg, $sum, $min, $max
db.movies.aggregate([
    {
        $group: {
            _id: '$year',
            runTimeAvg: {$avg: '$runtime'}
        }
    },
    {
        $sort: {runTimeAvg: -1}
    }
])

//연도별로 평점(imdb.rating)의 평균 리턴
db.movies.aggregate([
    {
        $group: {
            _id: '$year',
            ratingAvg: {$avg: '$imdb.rating'}
        }
    }
])

//연도별로 평점(imdb.rating)의 최소값, 최대값을 리턴
db.movies.aggregate([
    {
        $group: {
            _id: '$year',
            minRating: {$min: '$imdb.rating'},
            maxRating: {$max: '$imdb.rating'},
        }
    }
])

//$push : 그룹에 있는 모든 값들을 배열로 리턴
//연도별로 영화의 제목을 배열 리턴. 개수가 많은것 부터 리턴
db.movies.aggregate([
    {
        $group: {
            _id: '$year',
            titles: {$push: '$title'},
            count: {$sum: 1}
        }
    },
    {
        $sort: {count: -1}
    }
])

//$addToSet: 중복되지 않는 값들만 배열로 리턴
//연도별로 영화 장르(genres) 중복없이 배열 리턴
db.movies.aggregate([
    {
        //$unwind(풀다): 배열의 각 요소를 별도의 문서처럼 처리하는 함수 
        $unwind: '$genres'
    },
    {
        $group: {
            _id: '$year',
            genres: {$addToSet: '$genres'}
        }
    }
])

//$first, $last : 그룹에서 가장 첫번째 또는 마지막 문서를 리턴
db.movies.aggregate([
    {
        $sort: {'year': 1, 'title': 1} //group를 하기 위해서 정렬 세팅
    },
    {
        $group: {
            _id: '$year',
            firstMovie: {$first: '$title'},
            lastMovie: {$last: '$title'},
        }
    },
    {$sort: {_id: 1}} //결과물에 정렬
])


//'2011è' -> 2011 수정
db.movies.updateMany(
    {year: '2011è'},
    {$set: {year: 2011}}
)

//'2012è' -> 2012 수정
db.movies.updateMany(
    {year: '2012è'},
    {$set: {year: 2011}}
)

//è 같은 특수문자가 붙은 모든 연도 변환
db.movies.updateMany(
  {year: { $type: 'string' } },  // 문자열로 저장된 year만 대상
  [
    {
      $set: {
        year: {
          $toInt: {                        // ③ 문자열 → 정수 변환
            $getField: {                 // ② 매칭 결과 객체에서 match 값 꺼내기
              field: 'match',
              input: { $regexFind: { input: '$year', regex: /\d{4}/ } }  // ① 숫자 4자리 추출
            }
          }
        }
      }
    }
  ]
)

//결과값이 0이면 변환 완료
db.movies.countDocuments({year: {$type: 'string'}}) 

//$count: 파이프라인에서 들어오는 문서 수를 리턴 
db.movies.aggregate([
 { $match: { year: { $gte: 2000 } } },
 { $count: "movies_since_2000" }
]);

//$sort: 스테이지는 입력 문서를 지정된 필드를 기준으로 정렬
db.movies.aggregate([
 { $sort: { "year": 1, "title": 1 } }
]);


//연습문제
//1. 2000년 이후로 출시된 영화의 수는 얼마인가요?
db.movies.aggregate([
    {$match: {year: {$gte: 2000}}},
    {$count: 'total_moives'}
])

//2. 각 연도별로 출시된 영화의 수는 어떻게 되나요?
db.movies.aggregate([
    {$group : {_id: '$year', count: {$sum: 1}}},
    {$sort: {_id: 1}} //year 오름차순
])

//3. 가장 많은 영화가 출시된 연도는 언제인가요?
db.movies.aggregate([
    {
        $group: {
            _id: '$year',
            count: {$sum: 1}
        }
    },
    {
        $sort: {count: -1}
    },
    {$limit: 1}
])

//4. 각 연도별 평균 영화 러닝타임은 어떻게 되나요?
db.movies.aggregate([
    {
        $group: {
            _id: '$year',
            runTimeAvg: {$avg: '$runtime'}
        }
    },
    {
        $sort: {runTimeAvg: -1}
    }
])


//5. 가장 러닝타임이 긴 영화는 어떤 영화인가요?
db.movies.aggregate([
    {
        $sort: {runtime: -1},
    },
    {
        $limit: 1
    },
    {
        $project: {title: 1, year:1 , runtime: 1, _id: 0}
     }
])


//6. 각 영화 장르별 평균 IMDB 평점은 어떻게 되나요?
db.movies.aggregate([
    {
        $unwind: '$genres'
    },
    {
        $group: {
            _id: '$genres',
            ratingAvg: {$avg: '$imdb.rating'}
        }
    },
    {$sort: {ratingAvg: -1}}
])

//7. 각 연도별 영화 제목의 평균 길이는 어떻게 되나요?
db.movies.aggregate([
    {
        $group: {
            _id: '$year', //$strLenCP: 문자열의 길이를 문자 단위로 계산하는 연산자
            titleLenAvg: {$avg: {$strLenCP: {$toString: '$title'}}}
        }
    }
])

//8. 각 연도별로 가장 먼저 출시된 영화의 제목은 무엇인가요?
db.movies.aggregate([
    {
        $sort: {'year': 1, 'released': 1}//그룹하기 전에 정렬
    },
    {
        $group: {
            _id: '$year', firstMovie: {$first: '$title'}
        }
    },
    {$sort: {_id: 1}}
])


//9. 각 연도별로 가장 마지막에 출시된 영화의 제목은 무엇인가요?
db.movies.aggregate([
    {
        $sort: {'year': 1, 'released': 1}
    },
    {
        $group: {
            _id: '$year', lastMovie: {$last: '$title'}
        }
    },
    {$sort: {_id: 1}}
])


//10.각 연도별로 고유한 영화 장르는 어떻게 되나요?
db.movies.aggregate([
    {
        $unwind: '$genres'
    },
    {
        $group: {
            _id: '$year',
            uniqueGenres: {$addToSet: '$genres'}
        }
    },
    {
        $sort: {_id: 1}
    }
])

//$project: 출력 문서에 특정 필드를 선택 또는 필드의 형식 변환
db.movies.aggregate([
    {
        $project: {_id: 0, title: 1, year: 1}
    }
])

db.movies.aggregate([
    {
        $project: {
            title: 1,
            year: 1,
            releasedIn: {$concat: ['$title', '(', {$toString: '$year'}, ')']}
        }
    }
])

//$lookup: join을 위한 스테이지
//from(조인할 컬렉션), localField(현재 컬렉션에 조인 필드)
//foreignField(조인할 컬렉션 필드 ), as (조인된 결과를 저장할 필드)

db.comments.aggregate([
    {
        $lookup: {
            from: 'movies',
            localField: 'movie_id',
            foreignField: '_id',
            as: 'movie'
        }
    },
    {$sort: {movie: -1}}
])

//사용자가 입력한 모든 댓글 리턴
db.users.aggregate([
    {
        $lookup: {
            from: 'comments',
            localField: 'email',
            foreignField: 'email',
            as: 'user_comments'
        }
    },
    {
        $addFields: {commentCount: {$size: '$user_comments'}}
    },
    {
        $sort: {user_comments: -1}
    }
])

//$skip: 지정한 개수를 건너뛰는 문서를 리턴
db.movies.aggregate([
    {$skip: 3}
])

db.movies.aggregate([
    {
        $match: {runtime: {$gte: 100}}
    },
    {
        $project: {_id: 0, title: 1, runtime: 1},
     },
     {$skip: 5}
])

//$facet(결과의 분기): 각각의 결과 집합에 대한 출력을 생성
db.movies.aggregate([
    {
        $facet:
            {
                //연도별 영화 개수 집계
                movieCountYear
                //연도별 최대 imdb 평점 계산
            }
    }
])


















