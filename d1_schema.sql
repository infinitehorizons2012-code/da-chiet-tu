-- =============================================================================
-- Cloudflare D1 Schema cho dự án Đa Chiết Tự (da-chiet-tu)
-- Khớp 100% với các API trong functions/api/{auth,save,updates}.js
--
-- Cách khởi tạo local (chạy thử trên máy):
--   npx wrangler d1 execute hanzi-db --local --file=d1_schema.sql
--
-- Cách khởi tạo trên Cloudflare D1 thực tế (remote):
--   npx wrangler d1 execute hanzi-db --remote --file=d1_schema.sql
-- =============================================================================

CREATE TABLE IF NOT EXISTS users (
  username TEXT PRIMARY KEY,
  password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_progress (
  username TEXT NOT NULL,
  char TEXT NOT NULL,
  srs_data TEXT,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (username, char)
);

CREATE TABLE IF NOT EXISTS user_edits (
  char TEXT PRIMARY KEY,
  data TEXT,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Tài khoản admin mặc định (hãy đổi mật khẩu khi đưa vào sử dụng rộng rãi)
INSERT OR IGNORE INTO users (username, password) VALUES ('admin', 'admin');
