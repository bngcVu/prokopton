package practice.OOP;

class Calculator {
    int add(int a, int b) {
        return a + b;
    }
    double add(double a, double b) {
        return a + b;
    }

    int add(int a, int b, int c) {
        return a + b + c;
    }

    String add(String a, String b) {
        return a + b;
    }
}

public class B4_Polymorphism_Overload {
    public static void main(String[] args) {
        Calculator c = new Calculator();
        System.out.println(c.add(2,3));
        System.out.println(c.add(2.1,3.2));
        System.out.println(c.add(2,3, 3));
        System.out.println(c.add("Con"," Cho!"));
    }
}
