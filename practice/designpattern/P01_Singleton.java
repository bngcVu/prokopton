package practice.designpattern;

// Creational: chỉ có một instance duy nhất trong toàn chương trình.
class AppConfig {
    private static AppConfig instance;

    private AppConfig() {}

    static synchronized AppConfig getInstance() {
        if (instance == null) {
            instance = new AppConfig();
        }
        return instance;
    }
}

public class P01_Singleton {
    public static void main(String[] args) {
        AppConfig a = AppConfig.getInstance();
        AppConfig b = AppConfig.getInstance();
        System.out.println("Cùng một đối tượng: " + (a == b));
    }
}
