package practice.solid;

// Interface "béo" Worker ép Robot phải có eat(). Tách thành các interface nhỏ.
interface Workable {
    void work();
}

interface Eatable {
    void eat();
}

class Human implements Workable, Eatable {
    public void work() { System.out.println("Người làm việc"); }

    public void eat() { System.out.println("Người ăn trưa"); }
}

class Robot implements Workable {
    public void work() { System.out.println("Robot làm việc"); }
}

public class I_InterfaceSegregation {
    public static void main(String[] args) {
        Workable[] workers = { new Human(), new Robot() };
        for (Workable w : workers) {
            w.work();
        }
        new Human().eat();
    }
}
