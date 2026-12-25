package practice.designpattern;

// Structural: một giao diện đơn giản che nhiều hệ thống con phức tạp.
class Amplifier {
    void on() { System.out.println("Bật ampli"); }
}

class Projector {
    void on() { System.out.println("Bật máy chiếu"); }
}

class Player {
    void play(String movie) { System.out.println("Phát phim " + movie); }
}

class HomeTheaterFacade {
    private final Amplifier amp = new Amplifier();
    private final Projector projector = new Projector();
    private final Player player = new Player();

    void watch(String movie) {
        amp.on();
        projector.on();
        player.play(movie);
    }
}

public class P08_Facade {
    public static void main(String[] args) {
        new HomeTheaterFacade().watch("Inception");
    }
}
