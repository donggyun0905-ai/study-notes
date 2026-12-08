package moamall.common;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * DB 연결 관리 (싱글톤)
 * - 접속 정보는 환경 변수가 있으면 그 값을, 없으면 수업 PC 기본값(root / 1234)을 사용
 * - 실무에서는 Tomcat 커넥션 풀(JNDI DataSource)을 쓰지만, 수업에서는 흐름이 잘 보이도록 직접 연결
 */
public class DBConnectionMgr {

    private static final DBConnectionMgr instance = new DBConnectionMgr();

    private final String url;
    private final String user;
    private final String password;

    private DBConnectionMgr() {
        url = env("MOAMALL_DB_URL",
                "jdbc:mysql://localhost:3306/moamall?serverTimezone=Asia/Seoul&characterEncoding=UTF-8");
        user = env("MOAMALL_DB_USER", "root");
        password = env("MOAMALL_DB_PASSWORD", "1234");
        loadDriver();
    }

    public static DBConnectionMgr getInstance() {
        return instance;
    }

    /** MySQL 드라이버를 먼저 찾고, 없으면 MariaDB 드라이버를 사용 */
    private void loadDriver() {
        String[] drivers = {"com.mysql.cj.jdbc.Driver", "org.mariadb.jdbc.Driver"};
        for (String d : drivers) {
            try {
                Class.forName(d);
                return;
            } catch (ClassNotFoundException ignore) {
                // 다음 드라이버 시도
            }
        }
        System.out.println("[DBConnectionMgr] JDBC 드라이버를 찾을 수 없습니다. WEB-INF/lib에 mysql-connector-j jar를 넣으세요.");
    }

    private static String env(String key, String def) {
        String v = System.getenv(key);
        return (v == null || v.isBlank()) ? def : v;
    }

    public Connection getConnection() throws SQLException {
        return DriverManager.getConnection(url, user, password);
    }

    /** 사용한 자원을 역순으로 닫음 (null이어도 안전) */
    public void freeConnection(Connection con, Statement stmt, ResultSet rs) {
        try { if (rs != null) rs.close(); } catch (SQLException ignore) { }
        try { if (stmt != null) stmt.close(); } catch (SQLException ignore) { }
        try { if (con != null) con.close(); } catch (SQLException ignore) { }
    }

    public void freeConnection(Connection con, Statement stmt) {
        freeConnection(con, stmt, null);
    }

    /** 트랜잭션 실패 시 롤백 (예외는 삼킴) */
    public void rollback(Connection con) {
        try { if (con != null) con.rollback(); } catch (SQLException ignore) { }
    }
}
