package practice.solid;

// Vi phạm SRP: một class vừa chứa dữ liệu, vừa lưu file, vừa in báo cáo.
// Cách sửa: tách thành 3 class, mỗi class một lý do để thay đổi.
class Invoice {
    private final String customer;
    private final double amount;

    Invoice(String customer, double amount) {
        this.customer = customer;
        this.amount = amount;
    }

    String getCustomer() { return customer; }
    double getAmount() { return amount; }
}

class InvoiceRepository {
    void save(Invoice i) {
        System.out.println("Lưu hoá đơn của " + i.getCustomer());
    }
}

class InvoicePrinter {
    void print(Invoice i) {
        System.out.println("Hoá đơn: " + i.getCustomer() + " - " + i.getAmount());
    }
}

public class S_SingleResponsibility {
    public static void main(String[] args) {
        Invoice inv = new Invoice("An", 150000);
        new InvoiceRepository().save(inv);
        new InvoicePrinter().print(inv);
    }
}
