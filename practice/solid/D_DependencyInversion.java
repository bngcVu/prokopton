package practice.solid;

// UserService phụ thuộc vào interface UserRepository, không phụ thuộc DB cụ thể.
interface UserRepository {
    void save(String name);
}

class MySqlUserRepository implements UserRepository {
    public void save(String name) { System.out.println("MySQL lưu: " + name); }
}

class PostgresUserRepository implements UserRepository {
    public void save(String name) { System.out.println("PostgreSQL lưu: " + name); }
}

class UserService {
    private final UserRepository repo;

    UserService(UserRepository repo) { this.repo = repo; }

    void register(String name) { repo.save(name); }
}

public class D_DependencyInversion {
    public static void main(String[] args) {
        new UserService(new MySqlUserRepository()).register("An");
        new UserService(new PostgresUserRepository()).register("Bình");
    }
}
