package practice.solid;

// Hình vuông kế thừa hình chữ nhật sẽ phá hợp đồng setWidth/setHeight (vi phạm LSP).
// Cách sửa: cả hai cùng triển khai Shape, không kế thừa lẫn nhau.
interface Shape {
    double area();
}

class Rect implements Shape {
    private final double w, h;

    Rect(double w, double h) { this.w = w; this.h = h; }

    public double area() { return w * h; }
}

class Square implements Shape {
    private final double side;

    Square(double side) { this.side = side; }

    public double area() { return side * side; }
}

public class L_LiskovSubstitution {
    static void print(Shape s) {
        System.out.println("Diện tích: " + s.area());
    }

    public static void main(String[] args) {
        print(new Rect(3, 4));
        print(new Square(5));
    }
}
