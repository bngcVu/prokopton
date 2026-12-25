---
tags: [solid, java, luyện-tập, đề-bài]
---

# Đề luyện tập 5 nguyên tắc SOLID

> Lý thuyết: `notes/SOLID.md` · Bước trước: `practice/OOP/DE_LUYEN_OOP.md` · Bước tiếp theo: `practice/designpattern/DE_LUYEN_DESIGN_PATTERN.md`
> Cách làm: đọc đề, tự code vào ô **Bài làm**, chạy thử, rồi mới đối chiếu file tham khảo trong cùng thư mục.

## Lộ trình
- [ ] Bài 1 – SRP
- [ ] Bài 2 – OCP
- [ ] Bài 3 – LSP
- [ ] Bài 4 – ISP
- [ ] Bài 5 – DIP
- [ ] Bài 6 – Tổng hợp: tìm vi phạm ⭐

---

# Bài 1 – Đơn trách nhiệm (SRP)
Class `Invoice` hiện có các phương thức: `calculateTotal()`, `saveToFile()`, `printReport()`.
- Chỉ ra class này có mấy lý do để thay đổi.
- Tách thành các class mà mỗi class chỉ có một trách nhiệm.

**Bài làm:**
```java

```

> Tham khảo: `S_SingleResponsibility.java`

---

# Bài 2 – Đóng/Mở (OCP)
Class `PriceCalculator` dùng `if/else` theo loại giảm giá (không giảm, theo %, số tiền cố định).
- Viết lại sao cho thêm loại giảm giá mới (ví dụ giảm cho khách VIP) **mà không sửa** `PriceCalculator`.

**Bài làm:**
```java

```

> Tham khảo: `O_OpenClosed.java`

---

# Bài 3 – Thay thế Liskov (LSP)
`Square extends Rectangle` và override `setWidth`, `setHeight` để hai cạnh luôn bằng nhau.
- Viết đoạn code cho thấy kết quả sai khi dùng `Square` ở chỗ đang dùng `Rectangle`.
- Sửa thiết kế để không vi phạm LSP.

**Bài làm:**
```java

```

> Tham khảo: `L_LiskovSubstitution.java`

---

# Bài 4 – Tách interface (ISP)
Interface `Worker` có `work()` và `eat()`. Class `Robot` phải implement cả hai.
- Chỉ ra vấn đề.
- Tách interface sao cho `Robot` chỉ phải implement phần nó dùng.

**Bài làm:**
```java

```

> Tham khảo: `I_InterfaceSegregation.java`

---

# Bài 5 – Đảo ngược phụ thuộc (DIP)
`UserService` tạo trực tiếp `new MySqlUserRepository()` bên trong.
- Sửa để `UserService` phụ thuộc vào interface `UserRepository`.
- Đổi sang `PostgresUserRepository` mà **không sửa** `UserService`.

**Bài làm:**
```java

```

> Tham khảo: `D_DependencyInversion.java`

---

# Bài 6 – Tổng hợp: tìm vi phạm ⭐
Đoạn code dưới đây vi phạm ít nhất 3 nguyên tắc. Chỉ ra từng vi phạm và viết lại.

```java
class OrderService {
    private MySqlDatabase db = new MySqlDatabase();

    double total(String type, double price) {
        if (type.equals("normal")) return price;
        if (type.equals("vip")) return price * 0.9;
        return price;
    }

    void save(String order) { db.insert(order); }
    void sendEmail(String order) { System.out.println("Gửi mail: " + order); }
}
```

**Bài làm:**
1. Vi phạm nguyên tắc nào, ở đâu:
2. Code sau khi sửa:
```java

```

---

## Ghi chú sau khi luyện
- Lỗi mình hay mắc:
- Điều mình mới hiểu ra:
