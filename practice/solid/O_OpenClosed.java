package practice.solid;

// Thêm loại giảm giá mới bằng cách thêm class, không sửa code cũ.
interface Discount {
    double apply(double price);
}

class NoDiscount implements Discount {
    public double apply(double price) { return price; }
}

class PercentDiscount implements Discount {
    private final double percent;

    PercentDiscount(double percent) { this.percent = percent; }

    public double apply(double price) { return price * (1 - percent / 100); }
}

class FixedDiscount implements Discount {
    private final double amount;

    FixedDiscount(double amount) { this.amount = amount; }

    public double apply(double price) { return Math.max(0, price - amount); }
}

class PriceCalculator {
    double total(double price, Discount d) {
        return d.apply(price);
    }
}

public class O_OpenClosed {
    public static void main(String[] args) {
        PriceCalculator c = new PriceCalculator();
        System.out.println(c.total(100000, new NoDiscount()));
        System.out.println(c.total(100000, new PercentDiscount(10)));
        System.out.println(c.total(100000, new FixedDiscount(30000)));
    }
}
