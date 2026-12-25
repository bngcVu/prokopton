
package practice.OOP;

abstract class Employee {
    protected String name, id;

    public Employee(String name, String id) {
        this.name = name;
        this.id = id;
    }

    abstract double calculateSalary();
    abstract String getPosition();
}

class OfficeEmp extends Employee {
    private double luongCB;

    public OfficeEmp(String name, String id, double luong) {
        super(name, id);
        this.luongCB = luong;
    }

    @Override
    double calculateSalary() {
        return luongCB;
    }

    @Override
    String getPosition() {
        return "Nhân viên quèn thì làm gì có lương cao";
    }
}

class SalesEmp extends Employee {
    private double luongCB;
    private double bonus;

    public SalesEmp(String name, String id, double luongCB, double bonus) {
        super(name, id);
        this.luongCB = luongCB;
        this.bonus = bonus;
    }

    @Override
    double calculateSalary() {
        return luongCB + bonus;
    }

    @Override
    String getPosition() {
        return "Cầm đầu thiên hạ";
    }
}

public class B5_Polymorphism_Employee {
    public static void main(String[] args) {

        Employee[] emp = {
            new OfficeEmp("An", "001", 10000),
            new SalesEmp("Bình", "002", 20000, 5000)
        };

        for (Employee e : emp) {
            System.out.println("Tên: " + e.name);
            System.out.println("Mã: " + e.id);
            System.out.println("Chức vụ: " + e.getPosition());
            System.out.println("Lương: " + e.calculateSalary());
            System.out.println("---------------------");
        }
    }
}
