package practice.OOP;

class ConNguoi {
    protected String name;
    protected int age;

    public ConNguoi(String name, int age) {
        this.name = name;
        this.age = age;
    }

    public void introduce() {
        System.out.print("Tôi là " + name + ", " + age + " tuổi");
    }
}

class SinhVien extends ConNguoi {
    private String studentId;

    public SinhVien(String name, int age, String studentId) {
        super(name, age);
        this.studentId = studentId;
    }

    @Override
    public void introduce() {
        super.introduce();
        System.out.print(", mã SV: " + studentId);

    }
}
class GiangVien extends ConNguoi {
    private String subject;

    public GiangVien(String name, int age, String subject) {
        super(name, age);
        this.subject = subject;
    }

    @Override
    public void introduce() {
        super.introduce();
        System.out.print(", dạy môn" + subject);
    }
}
public class B2_Inheritance {
    public static void main(String[] args) {

        // Tạo đối tượng sinh viên
        SinhVien sv = new SinhVien("An", 20, "SV001");

        // Tạo đối tượng giảng viên
        GiangVien gv = new GiangVien("Bình", 35, "Java");

        // Gọi phương thức giới thiệu
        sv.introduce();
        gv.introduce();
    }
}
