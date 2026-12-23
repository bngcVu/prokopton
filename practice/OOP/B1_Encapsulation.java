package practice.OOP;

class BankAccount {
    private String owner;
    private double balance;

    public BankAccount(String owner, double balance) {
        this.owner = owner;
        this.balance = 500;
    }

    public void deposit(double amount) {
        if (amount <= 0) {
            System.out.println("Tiền nạp phải lớn hơn 0");
            return;
        }
        balance += amount;
    }
    public void withdraw(double amount) {
        if (amount > balance) {
            System.out.println("Không đủ số dư");
            return;
        }
        balance -= amount;
    }
    public double getBalance() {
        return balance;
    }
}

public class B1_Encapsulation {
    public static void main(String[] args) {
        BankAccount acc = new BankAccount("An", 1000);
        acc.deposit(100);
        acc.withdraw(30);
        acc.withdraw(500);
        System.out.println(acc.getBalance());
    }
}