package practice.designpattern;

// Behavioral: đổi thuật toán lúc chạy bằng cách thay đối tượng chiến lược.
interface ShippingStrategy {
    double fee(double weight);
}

class StandardShipping implements ShippingStrategy {
    public double fee(double weight) { return weight * 5000; }
}

class ExpressShipping implements ShippingStrategy {
    public double fee(double weight) { return weight * 12000 + 10000; }
}

class Order {
    private ShippingStrategy strategy;

    Order(ShippingStrategy s) { this.strategy = s; }

    void setStrategy(ShippingStrategy s) { this.strategy = s; }

    double shipping(double weight) { return strategy.fee(weight); }
}

public class P10_Strategy {
    public static void main(String[] args) {
        Order o = new Order(new StandardShipping());
        System.out.println("Thường: " + o.shipping(2));
        o.setStrategy(new ExpressShipping());
        System.out.println("Nhanh: " + o.shipping(2));
    }
}
