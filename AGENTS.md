# AGENTS.md — Quy Chuẩn Dự Án `da-chiet-tu` (Đa Chiết Tự)

Tài liệu này giúp AI Coding Agent (Antigravity, Cursor, Claude Code, v.v.) hiểu đúng kiến trúc và quy ước của dự án trước khi chỉnh sửa code hoặc dữ liệu.

## 1. Kiến trúc tổng thể
- **Frontend:** React 19 + Vite 8 (`src/App.jsx`, `src/TracNghiemTab.jsx`, `src/index.css`).
- **Backend:** Cloudflare Pages Functions (`functions/api/auth.js`, `functions/api/save.js`, `functions/api/updates.js`).
- **Database:** Cloudflare D1 binding tên `hanzi_db` (3 bảng: `users`, `user_progress`, `user_edits` — xem `d1_schema.sql`).
- **Static Data:** `public/data/research_data_1.json` (3.195 chữ) và `public/data/research_data_2.json` (3.186 chữ) được tải 1 lần lúc khởi chạy trong `App.jsx` vào mảng `researchDataObj`. `research_data_3.json` (3.184 chữ) là dữ liệu dự phòng chưa nạp mặc định.
- **Stroke Animation:** Thư viện `hanzi-writer` + dữ liệu nét SVG từ `https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0/${char}.json`.

## 2. Quy ước dữ liệu BẮT BUỘC GIỮ NGUYÊN
Không tự ý đổi tên các khóa (keys) dưới đây vì toàn bộ UI và API đang tham chiếu trực tiếp:
- Khóa định danh chữ: `'Chữ Trung Quốc'`
- Pinyin: `'Pinyin_Master (Pinyin Chuẩn Tổng Hợp 100%)'`
- Âm Hán Việt: `'Âm Hán Việt (Master 100%)'`
- Nghĩa: `'Nghĩa Tiếng Việt (Master 100%)'`
- Audio MP3: `'Link Âm Thanh Pinyin (Cloudinary MP3)'`
- Mnemonic: `'App_Mnemonic'`
- Linh kiện chiết tự: `'App_Comp_1'` đến `'App_Comp_12'` (định dạng chuẩn: `"白 Bạch (106)"` hoặc `"ký_tự HánViệt"`)
- Đáp án tô nét: `quiz_mapping` dạng `{ "App_Comp_1": [0, 1, 2], "App_Comp_2": [3, 4] }` (stroke index đếm từ 0)
- Tiến độ SRS (`item.srs`): Object theo 8 kỹ năng:
  `chiettu`, `han_pinyin`, `pinyin_han`, `han_hanviet`, `hanviet_han`, `han_nghia`, `han_mnemonic`, `mnemonic_han`
  với `status` thuộc `bat_dau | san_sang_thi | hat_mam | cay | hoa` và `streak` (số nguyên).

## 3. Quy tắc kỹ thuật quan trọng
1. **Cloudflare Pages 25 MiB Limit:**
   - Khi ghi hoặc cập nhật `public/data/research_data_*.json`, **BẮT BUỘC minify JSON** (`separators=(',', ':')` trong Python hoặc `JSON.stringify(data)` không indent trong JS). Không bao giờ lưu với `indent=2` vì sẽ vượt giới hạn 25 MiB/file của Cloudflare Pages.
2. **Tô màu từng nét trong HanziWriter:**
   - Luôn đọc `skill-hanzi-chiet-tu/SKILL.md` trước khi sửa `HanziDisplay`. Phải dùng kỹ thuật inline `<style>` CSS injection `.custom-hanzi-colors svg path:nth-child(idx + 1)` với `!important` để màu không bị reset khi chạy `animateCharacter()`.
3. **Phân quyền dữ liệu trong `/api/save`:**
   - `srs` được lưu riêng cho từng `username` trong bảng `user_progress`.
   - Các trường chỉnh sửa chữ (như `quiz_mapping`, `App_Comp_*`, `App_Mnemonic`) chỉ được lưu vào `user_edits` khi `username === 'admin'`.
4. **Kiểm tra sau khi sửa code:**
   - Luôn chạy `npm run build` để đảm bảo không có lỗi cú pháp JSX/Vite trước khi hoàn tất.
