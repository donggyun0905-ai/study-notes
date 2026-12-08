package moamall.coupon;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.util.ArrayList;
import java.util.List;

import moamall.common.DBConnectionMgr;

/** 쿠폰함: 사용 가능 · 사용 완료 · 만료 */
public class CouponMgr {

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    private static final String SELECT =
            "SELECT ci.*, c.coupon_name, c.seg_code, c.discount_type, c.discount_value, c.min_amount "
          + "  FROM coupon_issue ci JOIN coupon c ON c.coupon_id = ci.coupon_id WHERE ci.member_id = ? ";

    /** tab: able(사용 가능) · used(사용 완료) · expired(만료, 최근 3개월) */
    public List<CouponBean> getList(String memberId, String tab) {
        String cond;
        switch (tab == null ? "able" : tab) {
            case "used": cond = " AND ci.used_yn = 'Y' ORDER BY ci.issued_at DESC"; break;
            case "expired": cond = " AND ci.used_yn = 'N' AND ci.expire_at < NOW() "
                    + " AND ci.expire_at >= DATE_SUB(NOW(), INTERVAL 3 MONTH) ORDER BY ci.expire_at DESC"; break;
            default: cond = " AND ci.used_yn = 'N' AND ci.expire_at >= NOW() ORDER BY ci.expire_at";
        }
        return query(SELECT + cond, memberId);
    }

    public int count(String memberId, String tab) {
        return getList(memberId, tab).size();
    }

    /** 주문 화면에서 고를 수 있는 쿠폰 (사용 가능한 쿠폰 전부, 금액 조건은 화면에서 표시) */
    public List<CouponBean> getAvailable(String memberId) {
        return getList(memberId, "able");
    }

    /** 사용 가능한 쿠폰 하나 (주문 처리에서 잠금과 함께 다시 확인) */
    public static CouponBean lockAvailable(Connection con, String memberId, int issueNo) throws SQLException {
        try (PreparedStatement ps = con.prepareStatement(SELECT
                + " AND ci.issue_no = ? AND ci.used_yn = 'N' AND ci.expire_at >= NOW() FOR UPDATE")) {
            ps.setString(1, memberId);
            ps.setInt(2, issueNo);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? toBean(rs) : null;
            }
        }
    }

    private List<CouponBean> query(String sql, String memberId) {
        List<CouponBean> list = new ArrayList<>();
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setString(1, memberId);
            rs = ps.executeQuery();
            while (rs.next()) list.add(toBean(rs));
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    static CouponBean toBean(ResultSet rs) throws SQLException {
        CouponBean c = new CouponBean();
        c.setIssueNo(rs.getInt("issue_no"));
        c.setCouponId(rs.getInt("coupon_id"));
        c.setCouponName(rs.getString("coupon_name"));
        c.setSegCode(rs.getString("seg_code"));
        c.setDiscountType(rs.getString("discount_type"));
        c.setDiscountValue(rs.getInt("discount_value"));
        c.setMinAmount(rs.getInt("min_amount"));
        c.setUsedYn(rs.getString("used_yn"));
        int uo = rs.getInt("used_order_no");
        c.setUsedOrderNo(rs.wasNull() ? null : uo);
        int run = rs.getInt("run_id");
        c.setRunId(rs.wasNull() ? null : run);
        Timestamp t = rs.getTimestamp("issued_at");
        c.setIssuedAt(t.toLocalDateTime());
        c.setExpireAt(rs.getTimestamp("expire_at").toLocalDateTime());
        return c;
    }
}
