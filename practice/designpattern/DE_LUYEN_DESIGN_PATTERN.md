---
tags: [design-pattern, java, luyện-tập, đề-bài]
---

# Đề luyện tập 10 Design Pattern

> Bước trước: `practice/solid/DE_LUYEN_SOLID.md`
> Cách làm: đọc đề, tự code vào ô **Bài làm**, chạy thử, rồi mới đối chiếu file tham khảo trong cùng thư mục.

## Lộ trình
- [ ] Bài 1 – Singleton
- [ ] Bài 2 – Factory Method
- [ ] Bài 3 – Abstract Factory
- [ ] Bài 4 – Builder
- [ ] Bài 5 – Prototype
- [ ] Bài 6 – Adapter
- [ ] Bài 7 – Decorator
- [ ] Bài 8 – Facade
- [ ] Bài 9 – Observer
- [ ] Bài 10 – Strategy
- [ ] Bài 11 – Chọn pattern phù hợp 

---

# Bài 1 – Singleton
Viết class `AppConfig` chỉ cho phép tạo **một** đối tượng duy nhất.
- Constructor `private`, truy cập qua `getInstance()`.
- Trong `main`, gọi hai lần và kiểm tra hai biến có trỏ cùng một đối tượng không.

**Bài làm:**
```java

```
> Tham khảo: `P01_Singleton.java`

---

# Bài 2 – Factory Method
Có `interface Notification` với `send(String msg)`, hai lớp `EmailNotification` và `SmsNotification`.
- Viết `NotificationFactory.create(String type)` trả về đúng loại.
- Nơi gọi **không** dùng `new` trực tiếp.

**Bài làm:**
```java

```
> Tham khảo: `P02_FactoryMethod.java`

---

# Bài 3 – Abstract Factory
Một ứng dụng có giao diện sáng và tối, mỗi giao diện gồm `Button` và `Checkbox`.
- Viết `ThemeFactory` tạo ra cả họ đối tượng cùng giao diện.
- Đảm bảo không thể trộn nút sáng với ô chọn tối.

**Bài làm:**
```java

```
> Tham khảo: `P03_AbstractFactory.java`

---

# Bài 4 – Builder
Class `Pizza` có `size`, `cheese`, `pepperoni`.
- Viết `Pizza.Builder` với cách gọi nối tiếp `new Pizza.Builder().size("L").cheese().build()`.
- Câu hỏi: khi nào nên dùng Builder thay cho constructor nhiều tham số?

**Bài làm:**
```java

```
> Tham khảo: `P04_Builder.java`

---

# Bài 5 – Prototype
Class `Document` có `title`, `content`.
- Viết phương thức `copy()` tạo bản sao.
- Sửa `title` của bản sao và kiểm tra bản gốc không đổi.
- Câu hỏi: sao chép nông và sao chép sâu khác nhau thế nào?

**Bài làm:**
```java

```
> Tham khảo: `P05_Prototype.java`

---

# Bài 6 – Adapter
Có `LegacyMp3Player` với `playMp3(String)`, trong khi client dùng `MediaPlayer.play(String)`.
- Viết `Mp3Adapter` để client dùng player cũ mà không sửa code cũ.

**Bài làm:**
```java

```
> Tham khảo: `P06_Adapter.java`

---

# Bài 7 – Decorator
Có `Coffee` giá 20.000đ. Thêm sữa (+5.000đ) và đường (+2.000đ).
- Dùng Decorator để ghép được "cà phê + sữa + đường" mà không tạo class riêng cho từng tổ hợp.

**Bài làm:**
```java

```
> Tham khảo: `P07_Decorator.java`

---

# Bài 8 – Facade
Để xem phim cần bật `Amplifier`, `Projector`, rồi `Player.play()`.
- Viết `HomeTheaterFacade.watch(movie)` để client chỉ gọi một phương thức.

**Bài làm:**
```java

```
> Tham khảo: `P08_Facade.java`

---

# Bài 9 – Observer
Một `NewsChannel` đăng bài, nhiều `Reader` đăng ký nhận tin.
- Viết `subscribe()` và `publish()`; khi đăng bài, mọi người đăng ký đều nhận được.
- Mở rộng: thêm `unsubscribe()`.

**Bài làm:**
```java

```
> Tham khảo: `P09_Observer.java`

---

# Bài 10 – Strategy
Phí vận chuyển: thường (5.000đ/kg), nhanh (12.000đ/kg + 10.000đ).
- Viết `ShippingStrategy` và cho `Order` đổi cách tính phí **lúc chạy**, không dùng `if/else`.

**Bài làm:**
```java

```
> Tham khảo: `P10_Strategy.java`

---

# Bài 11 – Chọn pattern phù hợp ⭐
Với mỗi tình huống, chọn pattern và giải thích ngắn gọn.
1. Cần đúng một kết nối cơ sở dữ liệu dùng chung cho cả ứng dụng.
2. Thêm tính năng ghi log và nén dữ liệu cho một luồng ghi file, bật tắt tuỳ ý.
3. Nhiều màn hình cần cập nhật khi giá cổ phiếu thay đổi.
4. Thư viện bên thứ ba có giao diện khác với code của mình.
5. Đối tượng có hơn 8 tham số, nhiều tham số tuỳ chọn.

**Bài làm:**
1. 
2. 
3. 
4. 
5. 

---

## Ghi chú sau khi luyện
- Lỗi mình hay mắc:
- Điều mình mới hiểu ra:
