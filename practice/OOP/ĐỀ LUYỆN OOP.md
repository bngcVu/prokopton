---
tags: [oop, java, luyện-tập, đề-bài]
---

# Đề luyện tập 4 tính chất OOP

> Lý thuyết: [[OOP]] · Bước tiếp theo: [[SOLID]]
> Cách làm: đọc đề, tự code vào ô **Bài làm**, chạy thử, rồi mới đối chiếu với file đáp án [[Luyện tập OOP]].
> Chạy online nhanh nếu chưa cài Java: tìm "online java compiler".

## Lộ trình
- [ ] Bài 1 – Đóng gói
- [ ] Bài 2 – Kế thừa
- [ ] Bài 3 – Đa hình: override
- [ ] Bài 4 – Đa hình: overload
- [ ] Bài 5 – Đa hình: danh sách hình học
- [ ] Bài 6 – Đa hình: đoán output ⭐
- [ ] Bài 7 – Đa hình: hệ thống thanh toán ⭐
- [ ] Bài 8 – Trừu tượng
- [ ] Bài 9 – Mini project tổng hợp

---

# Bài 1 – Đóng gói (Encapsulation)
Tạo class `BankAccount`:
- Thuộc tính `private`: `owner`, `balance`.
- `deposit(double amount)`: chỉ nhận số tiền > 0.
- `withdraw(double amount)`: không cho rút quá số dư, in thông báo lỗi.
- `getBalance()`: chỉ có getter, **không có setter** cho `balance`.

Trong `main`: tạo tài khoản, nạp 100, rút 30, rút 500, in số dư.

**Bài làm:**
```java

```

> Đáp án: [[Luyện tập OOP]]

---

# Bài 2 – Kế thừa (Inheritance)
- Class cha `ConNguoi`: `name`, `age`, phương thức `introduce()`.
- Class con `SinhVien`: thêm `studentId`, **override** `introduce()` để in thêm mã sinh viên.
- Class con `GiangVien`: thêm `subject`, override `introduce()`.
- Dùng `super(...)` trong constructor và `super.introduce()` trong phương thức.

**Bài làm:**
```java

```

> Đáp án: [[Luyện tập OOP]]

---

# Bài 3 – Đa hình: Override (runtime)
- Class `Animal` có `sound()`.
- `Dog`, `Cat`, `Cow` override `sound()`.
- Tạo **mảng `Animal[]`** chứa cả 3 loại, dùng **một vòng lặp** gọi `sound()`.

Câu hỏi: vòng lặp có cần biết con nào là Dog hay Cat không?

**Bài làm:**
```java

```

> Đáp án: [[Luyện tập OOP]]

---

# Bài 4 – Đa hình: Overload (compile-time)
Viết class `Calculator` có nhiều phương thức **cùng tên `add`**:
- `add(int a, int b)`
- `add(double a, double b)`
- `add(int a, int b, int c)`
- `add(String a, String b)` (nối chuỗi)

Gọi thử từng loại và quan sát Java chọn phương thức nào.

**Bài làm:**
```java

```

> Đáp án: [[Luyện tập OOP]]

---

# Bài 5 – Đa hình: Danh sách hình học
- Class trừu tượng `Shape` có `abstract double area()` và `abstract String name()`.
- `Circle(r)`, `Rectangle(w, h)`, `Triangle(a, h)`.
- Trong `main`: tạo `List<Shape>`, in diện tích từng hình và **tổng diện tích**.
- Mở rộng: tìm hình có diện tích lớn nhất.

**Bài làm:**
```java

```

> Đáp án: [[Luyện tập OOP]]

---

# Bài 6 – Đa hình: Đoán output ⭐
**Không chạy code**, tự ghi ra output của từng dòng, rồi mới chạy để kiểm tra.

```java
class A {
    String name = "A";
    void show() { System.out.println("A.show"); }
    static void hello() { System.out.println("A.hello"); }
}

class B extends A {
    String name = "B";
    @Override
    void show() { System.out.println("B.show"); }
    static void hello() { System.out.println("B.hello"); }
    void onlyB() { System.out.println("B.onlyB"); }
}

public class Main {
    static void greet(A a) { System.out.println("greet A"); }
    static void greet(B b) { System.out.println("greet B"); }

    public static void main(String[] args) {
        A obj = new B();

        obj.show();                    // (1) ?
        System.out.println(obj.name);  // (2) ?
        obj.hello();                   // (3) ?
        // obj.onlyB();                // (4) chạy được không?
        ((B) obj).onlyB();             // (5) ?
        greet(obj);                    // (6) ?

        A a2 = new A();
        // ((B) a2).onlyB();           // (7) chuyện gì xảy ra?
    }
}
```

**Bài làm:**
1. 
2. 
3. 
4. 
5. 
6. 
7. 

> Đáp án: [[Luyện tập OOP]]

---

# Bài 7 – Đa hình: Hệ thống thanh toán ⭐
Một cửa hàng nhận nhiều kiểu thanh toán:
- `interface Payment` có `void pay(double amount)`.
- `CashPayment`, `CardPayment` (phí 2%), `MomoPayment` (giảm 5.000đ nếu đơn > 100.000đ).
- Class `Checkout` có phương thức `process(Payment p, double amount)`.
- **Yêu cầu:** `Checkout` **không được** có `if/else` hay `instanceof` để kiểm tra loại thanh toán.
- Mở rộng: thêm `ZaloPayPayment` mà **không sửa** `Checkout`.

**Bài làm:**
```java

```

> Đáp án: [[Luyện tập OOP]]

---

# Bài 8 – Trừu tượng (Abstraction)
- `abstract class Employee`: có `name`, `baseSalary`, phương thức thường `printInfo()` và **`abstract double calculateSalary()`**.
- `FullTimeEmployee`: lương = lương cơ bản + thưởng.
- `PartTimeEmployee`: lương = số giờ × đơn giá.
- `Intern`: lương cố định.
- Thử `new Employee(...)`: chuyện gì xảy ra?
- Câu hỏi: ở bài này dùng **abstract class** hay **interface** hợp hơn? Vì sao? (xem [[OOP#3. INTERFACE KHÁC ABSTRACT CLASS NHƯ THẾ NÀO?|Interface vs Abstract class]])

**Bài làm:**
```java

```

> Đáp án: [[Luyện tập OOP]]

---

# Bài 9 – Mini project: Quản lý thú cưng
Kết hợp cả 4 tính chất:
- **Trừu tượng:** `abstract class Pet` với `abstract void makeSound()` và `abstract double feedCost()`.
- **Đóng gói:** `name`, `age` là `private`, có getter; `age` không được âm.
- **Kế thừa:** `Dog`, `Cat`, `Fish` kế thừa `Pet`.
- **Đa hình:**
  - Interface `Trainable` (chỉ `Dog` implement) có `void doTrick()`.
  - Class `PetShop` có `List<Pet>`, phương thức `allSounds()`, `totalFeedCost()`, `trainAll()` (chỉ huấn luyện con nào là `Trainable`).

Tự làm hết bài này rồi gửi code để được nhận xét.

**Bài làm:**
```java

```

---

## Ghi chú sau khi luyện
- Lỗi mình hay mắc:
- Điều mình mới hiểu ra: