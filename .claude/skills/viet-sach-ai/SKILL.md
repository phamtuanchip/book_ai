---
name: viet-sach-ai
description: Biên tập và kiểm thử sách tiếng Việt về AI, prompting, công cụ lập trình và AI SDLC trong book_ai.
---

# Biên tập sách AI cho người lập trình

1. Đọc chương đang sửa trong `chapters/`, chương trước/sau, mục lục và phụ lục có liên kết. HTML nguồn là bản chính; không sửa PDF hoặc bản HTML gộp bằng tay.
2. Độc giả đã biết lập trình cơ bản nhưng chưa biết AI. Mở đầu bằng một tình huống có quyết định cụ thể, chẳng hạn chọn model khi có giới hạn độ trễ, rồi trình bày dữ kiện, phương án và cách tự kiểm. Xưng “bạn”, giải thích thuật ngữ lần đầu; bỏ câu đệm lặp, không cắt ví dụ cần để hiểu. Độ dài theo độ khó, không viết để đủ quota.
3. Tách kiến thức bền (quy trình đánh giá, giới hạn quyền) khỏi thông tin dễ đổi (tên model, CLI, giá, gói, điều kiện truy cập). Với thông tin dễ đổi, mở catalog/changelog/tài liệu nhà cung cấp, ghi nguồn chính thức và ngày kiểm tra; không gọi một lựa chọn là “mới nhất” nếu chỉ là bản pin để chạy lại. Không mặc định mọi region, IDE hay gói đều giống nhau.
4. Gắn nhãn mỗi khối: lệnh chạy được, prompt để đọc/chỉnh, giả mã, hoặc fixture. Dùng dữ liệu giả, ưu tiên một bài lab chạy không tài khoản, không key, không mạng. Không gán output giả cho model thật; bài nhanh chỉ minh họa cách đo, không kết luận chất lượng trên một ca.
5. Chạy đúng lệnh độc giả nhìn thấy từ checkout sạch. Ghi riêng test, build, API/SDK hoặc phần cứng chưa chạy. Với tác vụ AI, có ít nhất một ca thiếu dữ liệu, lỗi định dạng và kết quả bịa căn cứ; đừng coi trả về JSON đẹp là đạt.
6. Agent không tự được cấp quyền từ prompt hoặc skill. Đề xuất quyền tối thiểu, môi trường thử và bước con người duyệt trước hành động khó hoàn tác. Không đưa bí mật, dữ liệu khách hàng, hoặc chỉ dẫn thao tác với hệ thống đang chạy vào bài lab.
7. Chạy `node --test examples/eval-mau.test.js` và `python3 scripts/check-book.py`. Mở mục lục và ít nhất trang đã sửa. Chỉ chạy build PDF hoặc phát hành theo yêu cầu; ghi rõ bản HTML và PDF khi khác phiên bản.
