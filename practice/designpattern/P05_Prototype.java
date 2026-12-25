package practice.designpattern;

// Creational: tạo đối tượng mới bằng cách sao chép đối tượng mẫu.
class Document implements Cloneable {
    String title;
    String content;

    Document(String title, String content) {
        this.title = title;
        this.content = content;
    }

    Document copy() {
        try {
            return (Document) super.clone();
        } catch (CloneNotSupportedException e) {
            throw new AssertionError(e);
        }
    }
}

public class P05_Prototype {
    public static void main(String[] args) {
        Document template = new Document("Mẫu báo cáo", "Nội dung mẫu");
        Document d = template.copy();
        d.title = "Báo cáo ngày 25/12";
        System.out.println(template.title + " | " + d.title);
    }
}
