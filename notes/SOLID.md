SOLID là tập hợp 5 nguyên tắc thiết kế phần mềm giúp code dễ bảo trì, dễ mở rộng, dễ kiểm thử và hạn chế phụ thuốc không cần thiết giữa các thành phần

**SOLID gồm 5 nguyên tắc:**
- S: Single Responsibility Principle
- O: Open/ Close Principle
- L: Liskov Substitution Principle
- I: Interface Segregation Princible
- D: Dependency Inversion Principle

# S - Sigle Responsiblity Principle (SRP) - Đơn trách nhiệm
- Một class chỉ nên có một trách nhiệm duy nhất và chỉ nên có một lý do để thay đổi -> mỗi class nên tập trung một vấn đề cụ thể.
# O - Open/Close Principle (OCP)
- Một phần thực thể phần mềm(class, module, funcion,... ) nên mở rộng nhưng đóng đối với việc sửa đổi -> Khi muốn thêm chức năng mớ, nên mở rộng code hiện có thay vì phải sửa đổi logic đã hoạt động ổn định
- #### **Ví dụ: Vi phạm OCP**
	- Giả sử có hệ thống tính tiền giảm giá:

```
class Discount {
    public double calculate(String type, double price) {
        if (type.equals("STUDENT")) {
            return price * 0.9;
        }

        if (type.equals("VIP")) {
            return price * 0.8;
        }

        return price;
    }
}
```
- **Vấn đề:**
	- Nếu thêm loại giảm giá  <mark style="background: #FF5582A6;">EMPLOYEE</mark>, chúng ta phải sửa class <mark style="background: #FF5582A6;">Discount</mark> và thêm một điều kiện if.
	- Khi số lượng loại giảm giá tăng lên, code sẽ ngày càng phức tạp.
- #### **Cách áp dụng OCP**: Sử dụng Interface và Polymorphism

```
interface Discount {
    double calculate(double price);
}

class StudentDiscount implements Discount {
    public double calculate(double price) {
        return price * 0.9;
    }
}

class VIPDiscount implements Discount {
    public double calculate(double price) {
        return price * 0.8;
    }
}

class EmployeeDiscount implements Discount {
    public double calculate(double price) {
        return price * 0.85;
    }
}
```

- Khi cần thêm loại giảm giá mới, chỉ cần tạo class mới implement <mark style="background: #FF5582A6;">Discount</mark>
- **Kết quả:**
	- Hạn chế sửa đổi code cũ.
	- Dễ dàng mở rộng chức năng.
	- Giảm nguy cơ gây lỗi cho hệ thống đang hoạt động.
# L - Liskov Substitution Principle(LSP)
- Đối tượng của lớp con phải có thể thay thế đối tượng của lớp cha mà không thay đổi tính đúng đắn của chương trình --> <mark style="background: #FF5582A6;">Nếu class B kế thừa class A, thì những nơi sử dụng A, chúng ta có thể thay bằng B </mark>
**Vi phạm LSP**: 
- Giả sử có lớp Bird
```
class Bird {
    void fly() {
        System.out.println("Bird is flying");
    }
}
```
- Lớp Sparrow kế thừa Bird:

```
class Sparrow extends Bird {
    void fly() {
        System.out.println("Sparrow is flying");
    }
}
```
- Nhưng chim cánh cụt cũng là chim và không thể bay:

```
class Penguin extends Bird {
    void fly() {
        throw new UnsupportedOperationException(
            "Penguin cannot fly"
        );
    }
}
```
**Vấn đề:**
- Nếu chương trình gọi `fly()` trên mọi đối tượng `Bird`, đối tượng `Penguin` sẽ gây lỗi.
- Lớp con không còn tuân thủ hành vi mà lớp cha cam kết.
**Cách áp dụng LSP**
Tách hành vi bay thành Interface riêng:
```
interface Flyable {
    void fly();
}

class Bird {
    void eat() {
        System.out.println("Bird is eating");
    }
}

class Sparrow extends Bird implements Flyable {
    public void fly() {
        System.out.println("Sparrow is flying");
    }
}

class Penguin extends Bird {
    void swim() {
        System.out.println("Penguin is swimming");
    }
}
```

# I – Interface Segregation Principle(ISP)
- Một class không nên bị ép buộc phải triển khai những phương thức mà nó không sử dụng.
---> Thay vì tạo một Iterface lớn chưa nhiều chứ năng, hãy chia thành những Interface nhỏ theo tứng nhóm hành vi

**Vi phạm ISP**
Giả sử có Interface `Machine`:
```
interface Machine {
    void print();
    void scan();
    void fax();
}
```
- Một máy in thông thường chỉ có chức năng in nhưng vẫn phải triển khai cả scan và fax:
```
class BasicPrinter implements Machine {
    public void print() {
        System.out.println("Printing");
    }

    public void scan() {
        throw new UnsupportedOperationException();
    }

    public void fax() {
        throw new UnsupportedOperationException();
    }
}
```
**Vấn đề:**
- `BasicPrinter` bị ép triển khai những phương thức không cần thiết.
 **Cách áp dụng ISP**
- Chia Interface thành các nhóm chức năng nhỏ:
```
interface Printable {
    void print();
}

interface Scannable {
    void scan();
}

interface Faxable {
    void fax();
}

class BasicPrinter implements Printable {
    public void print() {
        System.out.println("Printing");
    }
}

class MultiFunctionPrinter
        implements Printable, Scannable, Faxable {

    public void print() {
        System.out.println("Printing");
    }

    public void scan() {
        System.out.println("Scanning");
    }

    public void fax() {
        System.out.println("Faxing");
    }
}
```
**Kết quả:**
- Mỗi class chỉ triển khai chức năng cần thiết.
- Interface nhỏ, dễ quản lý.
- Giảm phụ thuộc không cần thiết.
# D - Dependency Inversion Principle (DIP)
- Module cấp cao không nên phụ thuộc vào module cấp thấp. Cả hai nên phụ thuộc vào abstraction.
- Abstraction không nên phụ thuộc vào chi tiết triển khai. Chi tiết triển khai nên phụ thuộc vào abstraction.
---> <mark style="background: #FF5582A6;">Thay vì để một class phụ thuộc trực tiếp vào một class cụ thể, hãy để nó phụ thuộc vào Interface hoặc Abstract Class.</mark>

**Vi phạm DIP**
```
class MySQLDatabase {
    void save() {
        System.out.println("Save to MySQL");
    }
}

class UserService {
    private MySQLDatabase database =
        new MySQLDatabase();

    void saveUser() {
        database.save();
    }
}
```
**Vấn đề:**
- `UserService` phụ thuộc trực tiếp vào `MySQLDatabase`.
- Nếu muốn chuyển sang PostgreSQL, chúng ta phải sửa code của `UserService`.
**Cách áp dụng DIP**
- Tạo Interface chung:
```
interface Database {
    void save();
}

class MySQLDatabase implements Database {
    public void save() {
        System.out.println("Save to MySQL");
    }
}

class PostgreSQLDatabase implements Database {
    public void save() {
        System.out.println("Save to PostgreSQL");
    }
}

class UserService {
    private Database database;

    public UserService(Database database) {
        this.database = database;
    }

    void saveUser() {
        database.save();
    }
}
```
- Sử dụng:
```
UserService service =
    new UserService(new MySQLDatabase());

service.saveUser();
```
- Muốn đổi sang PostgreSQL:
```
UserService service =
    new UserService(new PostgreSQLDatabase());
```
- Không cần sửa logic bên trong `UserService`.
**Kết quả:**
- Giảm Coupling.
- Dễ thay đổi công nghệ.
- Dễ kiểm thử bằng cách truyền Database giả (Mock).

# TỔNG HỢP 5 NGUYÊN TẮC SOLID
**Single Responsibility**
- Mỗi class nên tập trung một vấn đề cụ thể.
**Open/Closed**
- Mở rộng chức năng, hạn chế sửa code cũ
**Liskov Substitution**
- Lớp con có thể thay thế lớp cha mà không phá vỡ tính đúng đắn.
**Interface Segregation**
- Không ép class triển khai phương thức không cần thiết
---> Thay vì tạo một Interface lớn chứa nhiều chức năng, hãy chia thành những Interface nhỏ theo từng nhóm hành vi
**Dependency Inversion**
- Phụ thuộc vào abstraction, không phụ thuộc trực tiếp vào implementation.