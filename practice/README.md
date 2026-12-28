# Luyện tập code

Bài tập Java theo từng chủ đề. Mỗi thư mục có một file đề luyện (`DE_LUYEN_*.md`) và các file code tương ứng. Lý thuyết nằm trong [`notes/`](../notes/).

## Lộ trình

OOP, rồi SOLID, rồi Design Pattern, rồi Architecture (sơ đồ).

| Thư mục | Đề luyện | Lý thuyết | Nội dung |
|---|---|---|---|
| [`OOP/`](OOP/) | [DE_LUYEN_OOP.md](OOP/DE_LUYEN_OOP.md) | [OOP_BASIC.md](../notes/OOP_BASIC.md) | 4 tính chất OOP |
| [`solid/`](solid/) | [DE_LUYEN_SOLID.md](solid/DE_LUYEN_SOLID.md) | [SOLID.md](../notes/SOLID.md) | 5 nguyên tắc SOLID |
| [`designpattern/`](designpattern/) | [DE_LUYEN_DESIGN_PATTERN.md](designpattern/DE_LUYEN_DESIGN_PATTERN.md) | chưa có | 10 design pattern |
| [`architecture/`](architecture/) | [DE_LUYEN_SEQUENCE_ER.md](architecture/DE_LUYEN_SEQUENCE_ER.md) | [sequence-diagram.md](../notes/sequence-diagram.md), [er-diagram.md](../notes/er-diagram.md) | Sequence diagram, ER diagram (không phải code Java) |

## Danh sách file code

### OOP
| File | Nội dung |
|---|---|
| [B1_Encapsulation.java](OOP/B1_Encapsulation.java) | Đóng gói |
| [B2_Inheritance.java](OOP/B2_Inheritance.java) | Kế thừa |
| [B3_Polymorphism.java](OOP/B3_Polymorphism.java) | Đa hình: override |
| [B4_Polymorphism_Overload.java](OOP/B4_Polymorphism_Overload.java) | Đa hình: overload |
| [B5_Polymorphism_Employee.java](OOP/B5_Polymorphism_Employee.java) | Đa hình: nhân viên |
| [B6_Polymorphism_Shape.java](OOP/B6_Polymorphism_Shape.java) | Đa hình: hình học |
| [B7_Polymorphism_Payment.java](OOP/B7_Polymorphism_Payment.java) | Đa hình: thanh toán |
| [B8_Abstraction.java](OOP/B8_Abstraction.java) | Trừu tượng |

### SOLID
| File | Nguyên tắc |
|---|---|
| [S_SingleResponsibility.java](solid/S_SingleResponsibility.java) | SRP |
| [O_OpenClosed.java](solid/O_OpenClosed.java) | OCP |
| [L_LiskovSubstitution.java](solid/L_LiskovSubstitution.java) | LSP |
| [I_InterfaceSegregation.java](solid/I_InterfaceSegregation.java) | ISP |
| [D_DependencyInversion.java](solid/D_DependencyInversion.java) | DIP |

### Design Pattern
| File | Pattern | Nhóm |
|---|---|---|
| [P01_Singleton.java](designpattern/P01_Singleton.java) | Singleton | Creational |
| [P02_FactoryMethod.java](designpattern/P02_FactoryMethod.java) | Factory Method | Creational |
| [P03_AbstractFactory.java](designpattern/P03_AbstractFactory.java) | Abstract Factory | Creational |
| [P04_Builder.java](designpattern/P04_Builder.java) | Builder | Creational |
| [P05_Prototype.java](designpattern/P05_Prototype.java) | Prototype | Creational |
| [P06_Adapter.java](designpattern/P06_Adapter.java) | Adapter | Structural |
| [P07_Decorator.java](designpattern/P07_Decorator.java) | Decorator | Structural |
| [P08_Facade.java](designpattern/P08_Facade.java) | Facade | Structural |
| [P09_Observer.java](designpattern/P09_Observer.java) | Observer | Behavioral |
| [P10_Strategy.java](designpattern/P10_Strategy.java) | Strategy | Behavioral |

### Architecture
| File | Nội dung |
|---|---|
| [DE_LUYEN_SEQUENCE_ER.md](architecture/DE_LUYEN_SEQUENCE_ER.md) | 5 đề Sequence diagram, 5 đề ER diagram, kèm gợi ý đáp án bằng Mermaid |
| [lms-schema.sql](architecture/lms-schema.sql) | Schema SQL của LMS theo ER diagram, chạy được bằng SQLite |

## Cách chạy

Mỗi file có `package practice.<thư mục>` và một hàm `main`. Ví dụ từ thư mục gốc repo:

```
javac -encoding UTF-8 -d out practice/solid/*.java
java -cp out practice.solid.O_OpenClosed
```

Với `OOP/` dùng `practice.OOP.B7_Polymorphism_Payment`, với design pattern dùng `practice.designpattern.P01_Singleton`.

Thư mục `architecture/` không có Java. Mở file `.md` bằng trình xem có hỗ trợ Mermaid (GitHub, VS Code). Chạy SQL: `sqlite3 lms.db < practice/architecture/lms-schema.sql`.
