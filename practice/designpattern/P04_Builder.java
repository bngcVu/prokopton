package practice.designpattern;

// Creational: dựng đối tượng nhiều thuộc tính từng bước, dễ đọc.
class Pizza {
    private final String size;
    private final boolean cheese;
    private final boolean pepperoni;

    private Pizza(Builder b) {
        this.size = b.size;
        this.cheese = b.cheese;
        this.pepperoni = b.pepperoni;
    }

    static class Builder {
        private String size = "M";
        private boolean cheese;
        private boolean pepperoni;

        Builder size(String s) { this.size = s; return this; }

        Builder cheese() { this.cheese = true; return this; }

        Builder pepperoni() { this.pepperoni = true; return this; }

        Pizza build() { return new Pizza(this); }
    }

    public String toString() {
        return "Pizza " + size + ", phô mai=" + cheese + ", pepperoni=" + pepperoni;
    }
}

public class P04_Builder {
    public static void main(String[] args) {
        Pizza p = new Pizza.Builder().size("L").cheese().pepperoni().build();
        System.out.println(p);
    }
}
