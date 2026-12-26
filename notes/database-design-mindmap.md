# Database design: kế hoạch học 26/12

## Normalization (chuẩn hoá)
- Mục tiêu
  - Giảm dữ liệu trùng lặp
  - Tránh lỗi thêm, sửa, xoá (anomaly)
- Các dạng chuẩn
  - 1NF: mỗi ô chỉ một giá trị
  - 2NF: không phụ thuộc một phần vào khoá chính
  - 3NF: không phụ thuộc bắc cầu
  - BCNF
- Ví dụ: tách bảng đơn hàng thành khách hàng, đơn hàng, chi tiết đơn

## Denormalization (phi chuẩn hoá)
- Khi nào dùng
  - Đọc nhiều hơn ghi
  - Báo cáo, thống kê
- Đánh đổi
  - Được: truy vấn nhanh, ít JOIN
  - Mất: dữ liệu trùng, khó giữ nhất quán
- Kỹ thuật
  - Nhân bản cột
  - Bảng tổng hợp

## Fact và Dimension tables
- Fact table
  - Chứa số đo (số lượng, điểm, doanh thu)
  - Khoá ngoại tới các dimension
  - Grain: một dòng đại diện cho cái gì
- Dimension table
  - Chứa thuộc tính mô tả (người dùng, thời gian, sản phẩm)
- Mô hình
  - Star schema
  - Snowflake schema

## Áp dụng vào game center (dự kiến, cần xác nhận)
- Bộ nội dung dùng lại cho nhiều game
- Điểm số và bảng xếp hạng
- Câu hỏi: phần nào cần chuẩn hoá, phần nào nên phi chuẩn hoá
