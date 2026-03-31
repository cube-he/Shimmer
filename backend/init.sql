-- 食光 (Shimmer) 数据库初始化
CREATE DATABASE IF NOT EXISTS shimmer_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE shimmer_db;

-- 设置时区
SET GLOBAL time_zone = '+8:00';
