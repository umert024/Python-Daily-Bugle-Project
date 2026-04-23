CREATE DATABASE daily_bugle;
USE daily_bugle;

-- 1: Users 
CREATE TABLE users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    email       VARCHAR(100) NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,   -- store hashed, never plain text
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2: Articles 
CREATE TABLE articles (
    id          VARCHAR(32)  PRIMARY KEY,   
    title       VARCHAR(500) NOT NULL,
    summary     TEXT,
    link        VARCHAR(1000),
    source      VARCHAR(100),
    category    VARCHAR(50),
    lang        VARCHAR(10),
    pub_date    VARCHAR(100),
    fetched_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 3: Bookmarks 
CREATE TABLE bookmarks (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    article_id  VARCHAR(32) NOT NULL,
    saved_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id),
    FOREIGN KEY (article_id) REFERENCES articles(id)
);

-- 4: Settings (replaces your JSON settings)
CREATE TABLE settings (
    user_id          INT PRIMARY KEY,
    auto_refresh     TINYINT(1) DEFAULT 1,
    refresh_interval INT        DEFAULT 15,
    email_alerts     TINYINT(1) DEFAULT 0,
    email_from       VARCHAR(100) DEFAULT '',
    email_to         VARCHAR(100) DEFAULT '',
    email_pass       VARCHAR(255) DEFAULT '',
    alert_keywords   TEXT        DEFAULT '',   
    selected_feeds   TEXT        DEFAULT '',   
    FOREIGN KEY (user_id) REFERENCES users(id)
);