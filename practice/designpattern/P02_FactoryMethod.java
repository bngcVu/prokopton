package practice.designpattern;

// Creational: tạo đối tượng qua factory, nơi gọi không dùng new trực tiếp.
interface Notification {
    void send(String msg);
}

class EmailNotification implements Notification {
    public void send(String msg) { System.out.println("Email: " + msg); }
}

class SmsNotification implements Notification {
    public void send(String msg) { System.out.println("SMS: " + msg); }
}

class NotificationFactory {
    static Notification create(String type) {
        if ("email".equals(type)) return new EmailNotification();
        if ("sms".equals(type)) return new SmsNotification();
        throw new IllegalArgumentException("Loại không hỗ trợ: " + type);
    }
}

public class P02_FactoryMethod {
    public static void main(String[] args) {
        NotificationFactory.create("email").send("Xin chào");
        NotificationFactory.create("sms").send("Xin chào");
    }
}
