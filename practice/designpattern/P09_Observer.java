package practice.designpattern;

import java.util.ArrayList;
import java.util.List;

// Behavioral: khi chủ thể đổi trạng thái, mọi người đăng ký đều được báo.
interface Subscriber {
    void update(String news);
}

class NewsChannel {
    private final List<Subscriber> subscribers = new ArrayList<Subscriber>();

    void subscribe(Subscriber s) { subscribers.add(s); }

    void publish(String news) {
        for (Subscriber s : subscribers) {
            s.update(news);
        }
    }
}

class Reader implements Subscriber {
    private final String name;

    Reader(String name) { this.name = name; }

    public void update(String news) { System.out.println(name + " nhận tin: " + news); }
}

public class P09_Observer {
    public static void main(String[] args) {
        NewsChannel ch = new NewsChannel();
        ch.subscribe(new Reader("An"));
        ch.subscribe(new Reader("Bình"));
        ch.publish("Có bài tập mới");
    }
}
