package practice.OOP;

interface Payment {
    void pay(double amount);
}

class CashPayment implements Payment {
    public void pay(double amount) {
        System.out.println("Trả tiền mặt: ");
    }
}

class CardPayment implements Payment {
    public void pay(double amount) {
        double total = amount * 1.02;
        System.out.println("Trả bằng thẻ: " + total);
    }
}

class MomoPayment implements Payment {
    public void pay(double amount) {
        if (amount > 10000) {
            double total = amount - 5000;
            System.out.println("Momo: " + total);
        }
    }
}

class Checkout {
    public void process(Payment p, double amount) {
        p.pay(amount);
    }
}

public class B7_Polymorphism_Payment {
    public static void main(String[] args) {
        Checkout c = new Checkout();
        c.process(new CashPayment(), 50000);
        c.process(new CardPayment(), 50000);
        c.process(new MomoPayment(), 50000);
    }
}
