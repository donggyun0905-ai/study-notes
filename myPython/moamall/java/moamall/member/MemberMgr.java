package moamall.member;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.util.concurrent.ConcurrentHashMap;

import moamall.common.DBConnectionMgr;

/** 회원: 로그인 · 가입 · 조회 */
public class MemberMgr {

    public static final int WELCOME_COUPON_ID = 1;   // 첫 주문 3,000원 쿠폰
    private static final int MAX_FAIL = 5;            // 로그인 실패 허용 횟수
    private static final long LOCK_MILLIS = 10 * 60 * 1000L; // 10분 제한

    /** 아이디별 로그인 실패 기록 (서버 메모리) : [실패 횟수, 마지막 실패 시각] */
    private static final ConcurrentHashMap<String, long[]> FAILS = new ConcurrentHashMap<>();

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    /** 비밀번호 SHA-256 (data.sql과 같은 방식). 실서비스는 솔트가 있는 bcrypt 권장 */
    public static String sha256(String plain) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            StringBuilder sb = new StringBuilder();
            for (byte b : md.digest(plain.getBytes(StandardCharsets.UTF_8))) sb.append(String.format("%02x", b));
            return sb.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    /** 로그인 제한 중이면 남은 분(1 이상), 아니면 0 */
    public int lockedMinutes(String id) {
        long[] f = FAILS.get(id);
        if (f == null || f[0] < MAX_FAIL) return 0;
        long left = f[1] + LOCK_MILLIS - System.currentTimeMillis();
        if (left <= 0) { FAILS.remove(id); return 0; }
        return (int) Math.ceil(left / 60000.0);
    }

    /**
     * 로그인 확인
     * @return 성공 시 회원, 아이디·비밀번호가 틀리면 null (탈퇴 회원은 status로 구분)
     */
    public MemberBean login(String id, String pw) {
        String sql = "SELECT * FROM member WHERE member_id = ? AND pw = ?";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setString(1, id);
            ps.setString(2, sha256(pw));
            rs = ps.executeQuery();
            if (rs.next()) {
                MemberBean m = toBean(rs);
                if ("ACTIVE".equals(m.getStatus())) {
                    FAILS.remove(id);
                    updateLastLogin(con, id);
                }
                return m;
            }
            // 실패 횟수 기록
            FAILS.compute(id, (k, v) -> v == null ? new long[]{1, System.currentTimeMillis()}
                    : new long[]{v[0] + 1, System.currentTimeMillis()});
            return null;
        } catch (SQLException e) {
            throw new RuntimeException("로그인 처리 중 오류", e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    private void updateLastLogin(Connection con, String id) throws SQLException {
        try (PreparedStatement ps = con.prepareStatement("UPDATE member SET last_login = NOW() WHERE member_id = ?")) {
            ps.setString(1, id);
            ps.executeUpdate();
        }
    }

    public boolean idExists(String id) {
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT 1 FROM member WHERE member_id = ?");
            ps.setString(1, id);
            rs = ps.executeQuery();
            return rs.next();
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** 회원가입 + 첫 주문 쿠폰 발급을 한 트랜잭션으로 */
    public void join(MemberBean m) {
        String sql = "INSERT INTO member (member_id, pw, name, phone, email, gender, birth_year, member_type, biz_name, "
                + "zipcode, address, address_detail, gu) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)";
        Connection con = null; PreparedStatement ps = null;
        try {
            con = pool.getConnection();
            con.setAutoCommit(false);
            ps = con.prepareStatement(sql);
            ps.setString(1, m.getMemberId());
            ps.setString(2, sha256(m.getPw()));
            ps.setString(3, m.getName());
            ps.setString(4, m.getPhone());
            ps.setString(5, m.getEmail());
            ps.setString(6, m.getGender());
            if (m.getBirthYear() == null) ps.setNull(7, java.sql.Types.SMALLINT); else ps.setInt(7, m.getBirthYear());
            ps.setString(8, m.getMemberType());
            ps.setString(9, m.getBizName());
            ps.setString(10, m.getZipcode());
            ps.setString(11, m.getAddress());
            ps.setString(12, m.getAddressDetail());
            ps.setString(13, m.getGu());
            ps.executeUpdate();
            ps.close();
            // 가입 축하 쿠폰 (유효 기간은 coupon.valid_days)
            ps = con.prepareStatement("INSERT INTO coupon_issue (coupon_id, member_id, expire_at) "
                    + "SELECT coupon_id, ?, DATE_ADD(NOW(), INTERVAL valid_days DAY) FROM coupon WHERE coupon_id = ? AND status = 'ON'");
            ps.setString(1, m.getMemberId());
            ps.setInt(2, WELCOME_COUPON_ID);
            ps.executeUpdate();
            con.commit();
        } catch (SQLException e) {
            pool.rollback(con);
            throw new RuntimeException("회원가입 처리 중 오류", e);
        } finally {
            pool.freeConnection(con, ps);
        }
    }

    public MemberBean getMember(String id) {
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT * FROM member WHERE member_id = ?");
            ps.setString(1, id);
            rs = ps.executeQuery();
            return rs.next() ? toBean(rs) : null;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    private MemberBean toBean(ResultSet rs) throws SQLException {
        MemberBean m = new MemberBean();
        m.setMemberId(rs.getString("member_id"));
        m.setName(rs.getString("name"));
        m.setPhone(rs.getString("phone"));
        m.setEmail(rs.getString("email"));
        m.setGender(rs.getString("gender"));
        int by = rs.getInt("birth_year");
        m.setBirthYear(rs.wasNull() ? null : by);
        m.setMemberType(rs.getString("member_type"));
        m.setBizName(rs.getString("biz_name"));
        m.setZipcode(rs.getString("zipcode"));
        m.setAddress(rs.getString("address"));
        m.setAddressDetail(rs.getString("address_detail"));
        m.setGu(rs.getString("gu"));
        m.setRole(rs.getString("role"));
        m.setStatus(rs.getString("status"));
        Timestamp j = rs.getTimestamp("join_date");
        m.setJoinDate(j == null ? null : j.toLocalDateTime());
        Timestamp l = rs.getTimestamp("last_login");
        m.setLastLogin(l == null ? null : l.toLocalDateTime());
        return m;
    }
}
