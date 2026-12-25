package practice.designpattern;

// Creational: tạo cả họ đối tượng liên quan (giao diện sáng / tối).
interface Button {
    void draw();
}

interface Checkbox {
    void draw();
}

class LightButton implements Button {
    public void draw() { System.out.println("Nút sáng"); }
}

class LightCheckbox implements Checkbox {
    public void draw() { System.out.println("Ô chọn sáng"); }
}

class DarkButton implements Button {
    public void draw() { System.out.println("Nút tối"); }
}

class DarkCheckbox implements Checkbox {
    public void draw() { System.out.println("Ô chọn tối"); }
}

interface ThemeFactory {
    Button createButton();

    Checkbox createCheckbox();
}

class LightTheme implements ThemeFactory {
    public Button createButton() { return new LightButton(); }

    public Checkbox createCheckbox() { return new LightCheckbox(); }
}

class DarkTheme implements ThemeFactory {
    public Button createButton() { return new DarkButton(); }

    public Checkbox createCheckbox() { return new DarkCheckbox(); }
}

public class P03_AbstractFactory {
    static void render(ThemeFactory f) {
        f.createButton().draw();
        f.createCheckbox().draw();
    }

    public static void main(String[] args) {
        render(new LightTheme());
        render(new DarkTheme());
    }
}
