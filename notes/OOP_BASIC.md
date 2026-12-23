![[Pasted image 20261222152958.png|wrap-right|gap-8|631]]
## 1. ĐA HÌNH LÀ NỀN O, L VÀ D
###  Class
- Class là bản thiết kế để tạo ra một đối tượng
- Ví dụ có class **SinhVien**, mô tả những thông tin và hành động của sinh viên:
	- Thuộc tính(**Attribute**): mã sinh viên, tên, tuổi, giới tính, ....
	- Phương thức(**Method**): Học tập, làm bài tập, thi,....

### Object
- Object là một thực thể được tạo ra từ Class 
- Ví dụ ta có class **SinhVien** được tạo ra từ 2 đối tượng:
	- Sinh viên A: Nguyễn Văn A, tuổi 20
	- Sinh viên B; Nguyễn Văn B, tuổi 23
###  Attribute
- Là những đặc điểm mô tả đối tượng. Ví dụ: tên, tuổi và giới tính
### Method 
- Là hành động mà đối tượng có thể thực hiện
## 2. BỐN TÍNH CHẤT OOP
### Encapsulation - Tính đóng gói
- Gom các dữ liệu và phương thức liên quan vào cùng một lớp, kiểm soát quyền truy cập
### Inheritance - Tính kế thừa
- Lớp con có thể kế thừa thuộc tính và phương thức từ lớp cha
- Ví dụ: **SinhVien** kế thừa từ **ConNguoi** có các thuộc tính như tên, tuổi, id
### Polymorphism - Tính đa hình
- Cùng một phương thức nhưng có thể tạo ra những hành vi khác nhau tùy đối tượng 
- Ví dụ: **Animal()::sound()** được **Dog** gọi để triển khai tiếng chó sủa, **Cat** thành tiếng mèo kêu --><font color="#7f7f7f"> Cùng một lời gọi hàm mà các đối tượng thể hiện một cách khác nhau</font>
### Abstraction - Tính trừu tượng
-  Chỉ hiển thị những thông tin cần thiết và ẩn đi cách triển khai phức tạp bên trong
- Ví dụ: Khi giao dịch ngân hàng ta biết được tiến đã được chuyển hay chưa nhưng không biết cách hệ thống vận hành bên trong như thế nào

# 2. INTERFACE KHÁC ABSTRACT CLASS NHƯ THẾ NÀO?
- Interface và abstract đều phục vụ **Abstraction** trong OOP 
	- Interface: Quy định một **Class** phải làm gì (What to do)
	- Abstract Class: Vừa quy định **sub-class** phải làm gì, vừa có thể cung cấp cách thực hiện chung (What to do + How to do)

| Interface                                              | Abstract class                                      |
| ------------------------------------------------------ | --------------------------------------------------- |
| Nhiều class cần dùng chung một hành vi            | Nhiều class có cùng thuộc tính và logic chung |
| Muốn bắt các lớp triển khai cùng một chức năng | Muốn chia sẻ code giữa các lớp con             |
# 3. GIẢM COUPLING, TĂNG COHESION
- Giảm coupling và tăng cohesion là những nguyên tắc thiết kế phần mền quan trọng nhất trong OOP và Software Engineering --> có cấu trúc tốt, dễ mở rộng, dễ bảo trì và hạn chế ảnh hưởng lẫn nhau giữa các phần
	- **Low Coupling:** Các class ít phụ thuộc vào nhau -> Giảm phụ thuộc
	- **High Cohesion:** Các thành phần bên trong một class tập trung giải quyết một nhiệm vụ rõ ràng --> Tăng tính liên kết
## Coupling là gì?
- **Coupling** (độ kết dính các thành phần theo định nghĩa phụ thuộc) thể hiện mức độ một class hoặc module phụ thuộc vào class hoặc module khác.
	- High Coupling: Phụ thuộc nhiều -> Fix bằng cách sử dụng interface
	- Low Coupling: Phụ thuộc ít
## Cohesion là gì?
- **Cohension**(tính gắn kết nội bộ) thể hiện mức độ liên quan giữa các nhiệu vụ mà một class hoặc một module đảm nhiệm
	- High Cohesion: Các chức năng trong class liên quan chặt chẽ, cùng phục vụ một mục đích
	- Low Cohesion: Một class đảm nhiệm quá nhiều nhiệm vụ không liên quan
## So sánh Coupling và Cohesion

| Tiêu chí  | Coupling                                           | Cohesion                                                      |
| ---------- | -------------------------------------------------- | ------------------------------------------------------------- |
| Ý nghĩa  | Mực độ phụ thuộc giữa các class hoặc module | Mục độ liên quan bên trong class hoặc module               |
| Mong muốn | **Low**                                            | **High**                                                      |
| Phạm vi   | Giữa các class/ module                           | Bên trong một class/ module                                  |
| Mục đích | Giảm ảnh hưởng/ phụ thuộc lẫn nhau           | Tăng tính liên kết -> Tập trung giải quyết một vấn đề |



