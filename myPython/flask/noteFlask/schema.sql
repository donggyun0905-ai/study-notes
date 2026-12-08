-- 데이터베이스 및 메모 테이블 생성
CREATE DATABASE IF NOT EXISTS mydb DEFAULT CHARACTER SET utf8mb4;
USE mydb;

CREATE TABLE IF NOT EXISTS memo (
    id          INT AUTO_INCREMENT PRIMARY KEY,      -- 메모 번호(자동 증가)
    content     TEXT NOT NULL,                       -- 메모 내용
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP   -- 작성 시각(자동 입력)
);
