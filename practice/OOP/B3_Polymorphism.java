package practice.OOP;


class Animal {
    public void sound() {
        System.out.println("...");
    }
}

class Dog extends Animal {
    @Override
    public void sound() {
        System.out.println("Gâu gâu");
    }
}
class Cat extends Animal {
    @Override
    public void sound() {
        System.out.println("Meo meo");
    }
}

public class B3_Polymorphism {
    public static void main(String[] args) {
        Animal[] animals = {new Dog(), new Cat()};
        for (Animal a: animals) {
            a.sound();
        }
    }
}