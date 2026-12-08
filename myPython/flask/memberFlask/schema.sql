-- 데이터베이스 및 회원 테이블 생성
CREATE DATABASE IF NOT EXISTS flaskdb DEFAULT CHARACTER SET utf8mb4;
USE flaskdb;

CREATE TABLE IF NOT EXISTS member (
    id   VARCHAR(20)  PRIMARY KEY,   -- 아이디
    pwd  VARCHAR(255) NOT NULL,      -- 비밀번호(해시 저장)
    name VARCHAR(30)  NOT NULL,      -- 이름
    age  INT                         -- 나이
);
