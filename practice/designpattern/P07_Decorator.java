package practice.designpattern;

// Structural: thêm chức năng cho đối tượng mà không sửa class gốc.
interface Coffee {
    double cost();

    String name();
}

class BasicCoffee implements Coffee {
    public double cost() { return 20000; }

    public String name() { return "Cà phê"; }
}

abstract class CoffeeDecorator implements Coffee {
    protected final Coffee inner;

    CoffeeDecorator(Coffee inner) { this.inner = inner; }
}

class MilkDecorator extends CoffeeDecorator {
    MilkDecorator(Coffee c) { super(c); }

    public double cost() { return inner.cost() + 5000; }

    public String name() { return inner.name() + " + sữa"; }
}

class SugarDecorator extends CoffeeDecorator {
    SugarDecorator(Coffee c) { super(c); }

    public double cost() { return inner.cost() + 2000; }

    public String name() { return inner.name() + " + đường"; }
}

public class P07_Decorator {
    public static void main(String[] args) {
        Coffee c = new SugarDecorator(new MilkDecorator(new BasicCoffee()));
        System.out.println(c.name() + ": " + c.cost());
    }
}
