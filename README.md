# Dự án Đa Chiết Tự (`da-chiet-tu`) — Hướng Dẫn Bàn Giao & Phát Triển

Ứng dụng web học chữ Hán theo phương pháp **Chiết tự** (tách linh kiện/bộ thủ, tô màu từng nét khi viết bằng `hanzi-writer`), kết hợp **Âm Hán Việt**, **Pinyin có âm thanh**, **Mnemonic (mẹo nhớ)**, **Hệ thống ôn tập ngắt quãng (SRS 5 cấp độ × 8 kỹ năng)** và **Trắc nghiệm tương tác (XP / LP)**.

- **Bản đang chạy (Live):** https://da-chiet-tu.pages.dev/
- **GitHub Repository:** https://github.com/infinitehorizons2012-code/da-chiet-tu

---

## 1. Cấu trúc cốt lõi của Web App

> **Lưu ý về thư mục gốc:** Thư mục gốc của repo hiện còn lưu lại nhiều script Python cào dữ liệu/xử lý Excel cũ (`scrape_*.py`, `append_*.py`, `test_*.py`, `*.xlsx`, `seed_*.sql`). Khi phát triển tiếp Web App, bạn **chỉ cần quan tâm đến các file/thư mục cốt lõi dưới đây**:

```text
da-chiet-tu/
├── index.html                  # Trang gốc Vite
├── package.json                # Dependencies (React 19, Vite 8, HanziWriter)
├── package-lock.json           # Lockfile cố định phiên bản
├── vite.config.js              # Cấu hình build Vite
├── wrangler.toml               # Cấu hình Cloudflare Pages + D1 binding (hanzi_db)
├── d1_schema.sql               # Schema SQL chuẩn để tạo 3 bảng D1 (users, user_progress, user_edits)
├── README.md                   # File hướng dẫn này
├── AGENTS.md                   # Quy tắc & bối cảnh kỹ thuật cho AI (Antigravity / Cursor / Claude...)
├── src/
│   ├── main.jsx                # Entry point React
│   ├── App.jsx                 # Luồng chính: Đăng nhập, Tra cứu, Nghiên cứu, Chiết tự Admin, Tổng hợp, Luyện tập
│   ├── TracNghiemTab.jsx       # Module Trắc nghiệm 8 kỹ năng + chấm điểm XP/LP + cập nhật SRS
│   ├── index.css / App.css     # Giao diện & CSS
│   └── assets/                 # Hình ảnh tĩnh
├── public/
│   └── data/
│       ├── research_data_1.json # 3.195 chữ thông dụng nhất (~18.7 MB, đã minify) — ĐANG NẠP
│       ├── research_data_2.json # 3.186 chữ tiếp theo (~15.2 MB, đã minify) — ĐANG NẠP
│       └── research_data_3.json # 3.184 chữ ít gặp hơn (~13.8 MB) — dự phòng, chưa nạp mặc định
├── functions/api/              # Cloudflare Pages Functions (Backend API)
│   ├── auth.js                 # POST /api/auth?action=login|register|delete
│   ├── updates.js              # GET  /api/updates?username=<user>
│   └── save.js                 # POST /api/save (lưu SRS theo user & dữ liệu sửa của admin)
├── scripts/
│   └── fetch_and_sync.py       # Kéo dữ liệu admin đã sửa từ Cloudflare về gộp vào research_data_1.json (tự minify)
└── skill-hanzi-chiet-tu/
    └── SKILL.md                # Tài liệu kỹ thuật tô màu nét chữ HanziWriter (CSS Injection)
```

---

## 2. Yêu cầu môi trường

- **Node.js** phiên bản **20 trở lên** (khuyến nghị Node 20 LTS hoặc 22 LTS).
- **npm** (đi kèm Node.js).
- *(Tùy chọn)* **Python 3.10+** nếu muốn chạy script `scripts/fetch_and_sync.py`.
- *(Tùy chọn)* Tài khoản **Cloudflare** nếu muốn deploy lên domain `.pages.dev` riêng.

---

## 3. Hướng dẫn cài đặt & chạy thử trên máy (Local)

### Bước 1: Clone repo & cài đặt thư viện
```bash
git clone https://github.com/infinitehorizons2012-code/da-chiet-tu.git
cd da-chiet-tu
npm install
```

### Bước 2: Chạy full-stack (Có Đăng nhập, Lưu tiến độ SRS & Admin — KHUYẾN NGHỊ)
Vì ứng dụng có màn hình đăng nhập gọi API `/api/auth` kết nối Cloudflare D1, bạn nên chạy bằng **Wrangler** (mô phỏng đầy đủ Cloudflare Pages + D1 ngay trên máy, không cần tài khoản Cloudflare):

```bash
# 1. Build bản frontend ra thư mục dist/
npm run build

# 2. Khởi tạo database D1 cục bộ từ d1_schema.sql (chỉ cần làm 1 lần)
npx wrangler d1 execute hanzi-db --local --file=d1_schema.sql

# 3. Chạy server local kèm Functions & D1
npx wrangler pages dev dist --d1 hanzi_db=hanzi-db
```

Sau đó mở trình duyệt tại địa chỉ hiển thị (thường là `http://localhost:8788`).
- **Tài khoản Admin mặc định:** `admin` / `admin` (có quyền sửa thông tin chữ & tô nét chiết tự `quiz_mapping`).
- Bạn cũng có thể bấm **"Đăng ký"** để tạo tài khoản học viên mới (ví dụ: `bebi`).

> **Lưu ý khi dùng `npm run dev`:** Chạy `npm run dev` chỉ khởi động Vite frontend, KHÔNG có `/api/auth`, `/api/updates`, `/api/save` nên sẽ báo lỗi kết nối ở màn hình Đăng nhập. Muốn hot-reload kèm API D1, chạy 2 terminal song song:
> - Terminal 1: `npm run dev` (cổng `5173`)
> - Terminal 2: `npx wrangler pages dev --d1 hanzi_db=hanzi-db --proxy 5173`

---

## 4. Kiến trúc chức năng chính

1. **Tra cứu (`tracuu`)** gồm 3 tab con:
   - **Tra Cứu Nhanh (`LookupTab`)**: Tìm 1 chữ Hán, xem Pinyin, âm thanh MP3 (Cloudinary), Hán Việt, nghĩa, mnemonic, linh kiện cấu thành và animation cách viết tô màu từng bộ thủ (`HanziWriter`).
   - **Nghiên Cứu Chi Tiết (`ResearchTab`)**: Xem toàn bộ 71 trường dữ liệu nghiên cứu của chữ; tài khoản `admin` có thể chỉnh sửa trực tiếp và lưu lên D1.
   - **Chiết Tự - Tô nét (`ChietTuAdminTab`)**: Công cụ cho `admin` chọn linh kiện (`App_Comp_1..12`) rồi click lên từng nét SVG để lưu đáp án `quiz_mapping`.
2. **Tổng hợp (`tonghop` — `TongHopTab`)**:
   - Lọc chữ theo: `Tìm Kiếm`, `9000`, `HSK1–HSK6` (có menu con `Tổng` & `Lesson 1..15`), `Chữ Nho` (chia nhóm 5 chữ), `Chỉ Âm`, `Components`, `Characters`.
   - Có nút **Ghim** vị trí và nút **`+`** thêm chữ vào danh sách Luyện tập.
3. **Luyện tập (`luyentap` — `LuyenTapTab`)**:
   - Quản lý chữ theo 5 trạng thái SRS: `🆕 Bắt đầu` → `🎯 Sẵn sàng thi` → `🌱 Hạt mầm` → `🌲 Cây` → `🌸 Hoa`.
   - Mỗi chữ theo dõi độc lập **8 kỹ năng**: `chiettu`, `han_pinyin`, `pinyin_han`, `han_hanviet`, `hanviet_han`, `han_nghia`, `han_mnemonic`, `mnemonic_han`.
4. **Trắc nghiệm (`tracnghiem` — `TracNghiemTab`)**:
   - Luyện thi theo từng kỹ năng, phát âm thanh Pinyin, tích điểm **XP / LP**, tự động nâng/hạ cấp SRS và lưu về `/api/save`.

---

## 5. Các đầu việc đang làm dở / Gợi ý phát triển tiếp

1. **Bổ sung danh sách từ vựng HSK theo từng Lesson:**
   - Trong `src/App.jsx` (biến `hskVocab` khoảng dòng 1109), hiện mới có `HSK1 - Lesson 1` đến `HSK1 - Lesson 5`. Menu UI đã dựng sẵn `Lesson 1..15` cho `HSK1–HSK6` — chỉ cần điền tiếp danh sách chữ vào `hskVocab` (hoặc tách ra file `src/data/hskVocab.js`).
2. **Tô nét chiết tự (`quiz_mapping`) & hoàn thiện linh kiện (`App_Comp_1..12`):**
   - Đăng nhập bằng `admin`/`admin` → tab **Chiết Tự (Tô nét)** để gán nét vẽ cho các bộ thủ.
3. **Tách nhỏ file `src/App.jsx`:**
   - Hiện `src/App.jsx` dài ~1.558 dòng chứa tất cả các tab. Có thể tách dần thành các component riêng (`LoginScreen.jsx`, `LookupTab.jsx`, `ResearchTab.jsx`, `ChietTuAdminTab.jsx`, `TongHopTab.jsx`, `LuyenTapTab.jsx`).
4. **Nâng cấp bảo mật đăng nhập (khi mở cho nhiều người dùng):**
   - Hiện `functions/api/auth.js` đang lưu mật khẩu plain text và hardcode `admin`/`admin`. Khi mở rộng, nên hash mật khẩu và dùng session token/cookie.

---

## 6. Lưu ý kỹ thuật CỰC KỲ QUAN TRỌNG

> **⚠️ Giới hạn 25 MiB/file của Cloudflare Pages:**
> Cloudflare Pages từ chối upload bất kỳ file tĩnh nào lớn hơn **25 MiB** (sẽ gây lỗi 404 / màn hình trắng khi tải `research_data_1.json`).
> - Luôn lưu `public/data/research_data_*.json` ở dạng **minified** (không `indent=2`).
> - Khi đồng bộ dữ liệu admin từ Cloudflare về master JSON, dùng `python scripts/fetch_and_sync.py` (đã tự động minify và cảnh báo nếu chạm ngưỡng 24 MB).

> **⚠️ Về `wrangler.toml` và D1 Database:**
> - File `wrangler.toml` đang trỏ `database_id` về D1 của chủ dự án.
> - **Nếu deploy lên tài khoản Cloudflare riêng:** Hãy tạo D1 mới (`npx wrangler d1 create hanzi-db`), cập nhật `database_id` mới vào `wrangler.toml`, chạy `d1_schema.sql` lên D1 mới, rồi mới deploy.

---

## 7. Hướng dẫn Deploy lên Cloudflare Pages (cho tài khoản riêng)

```bash
# 1. Đăng nhập Cloudflare CLI
npx wrangler login

# 2. Tạo database D1 mới (chép database_id sinh ra dán vào wrangler.toml)
npx wrangler d1 create hanzi-db

# 3. Tạo bảng trên D1 remote
npx wrangler d1 execute hanzi-db --remote --file=d1_schema.sql

# 4. Build và deploy lên Cloudflare Pages
npm run build
npx wrangler pages deploy dist --project-name=da-chiet-tu
```

---

## 8. Dùng chung với AI (Antigravity / Cursor / Claude Code)

Nếu mở thư mục này bằng **Antigravity** (hoặc công cụ AI tương tự), hãy nhắc AI đọc file **`AGENTS.md`** trước khi sửa code để AI nắm chuẩn cấu trúc dữ liệu, API và quy tắc dự án, tránh tự ý phá vỡ định dạng sẵn có.
