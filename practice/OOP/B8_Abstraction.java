package practice.OOP;


abstract class Staff {
    protected String name;
    protected double baseSalary;

    public Staff(String name, double baseSalary) {
        this.name = name;
        this.baseSalary = baseSalary;
    }
    public void printInfo() {
        System.out.println("Tên: " + name);
        System.out.println("Lương: " + calculateSalary());
    }

    public abstract double calculateSalary();
}

class FullTimeEmployee extends Staff {
    private double  bonus;

    public FullTimeEmployee(String name, double baseSalary, double bonus) {
        super(name, baseSalary);
        this.bonus = bonus;
    }

    @Override
    public double calculateSalary() {
        return baseSalary + bonus;
    }
}

class PartTimeEmployee extends Staff {
    private double hour, price;
    public PartTimeEmployee(String name, double hour, double price) {
        super(name, 0);
        this.hour = hour;
        this.price = price;
    }

    @Override
    public double calculateSalary() {
        return hour * price;
    }
}

class Intern extends Staff {
    private double fixed;
    public Intern(String name,  double fixed) {
        super(name, 0);
        this.fixed = fixed;
    }

    @Override
    public double calculateSalary() {
        return fixed;
    }
}
public class B8_Abstraction {

    public static void main(String[] args) {

        Staff[] employees = {
            new FullTimeEmployee("An", 15000000, 2000000),
            new PartTimeEmployee("Binh", 80, 50000),
            new Intern("Cuong", 3000000)
        };

        for (Staff e : employees) {
            e.printInfo();
            System.out.println("----------------");
        }
    }
}
