package moamall.review;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

import moamall.common.DBConnectionMgr;

/** 후기: 목록 · 요약 · 작성 가능 여부 · 등록 */
public class ReviewMgr {

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    public List<ReviewBean> getList(int productNo, int start, int cnt) {
        List<ReviewBean> list = new ArrayList<>();
        String sql = "SELECT * FROM review WHERE product_no = ? ORDER BY reg_date DESC, review_no DESC LIMIT ?, ?";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, productNo);
            ps.setInt(2, start);
            ps.setInt(3, cnt);
            rs = ps.executeQuery();
            while (rs.next()) {
                ReviewBean r = new ReviewBean();
                r.setReviewNo(rs.getInt("review_no"));
                r.setProductNo(rs.getInt("product_no"));
                r.setOrderNo(rs.getInt("order_no"));
                r.setMemberId(rs.getString("member_id"));
                r.setRating(rs.getInt("rating"));
                r.setContent(rs.getString("content"));
                r.setRegDate(rs.getTimestamp("reg_date").toLocalDateTime());
                list.add(r);
            }
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** 별점 5점 비율(%) */
    public int getFivePercent(int productNo) {
        String sql = "SELECT COALESCE(ROUND(SUM(rating = 5) * 100 / COUNT(*)), 0) FROM review WHERE product_no = ?";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, productNo);
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /**
     * 후기를 쓸 수 있는지 확인
     * @return null이면 작성 가능, 아니면 안내 문구
     */
    public String checkWritable(String memberId, int orderNo, int productNo) {
        String sql = "SELECT o.status, "
                + "       EXISTS(SELECT 1 FROM review r WHERE r.order_no = o.order_no AND r.product_no = oi.product_no) AS written "
                + "  FROM orders o JOIN order_item oi ON oi.order_no = o.order_no "
                + " WHERE o.order_no = ? AND o.member_id = ? AND oi.product_no = ?";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, orderNo);
            ps.setString(2, memberId);
            ps.setInt(3, productNo);
            rs = ps.executeQuery();
            if (!rs.next()) return "후기를 쓸 수 없는 주문입니다.";
            if (!"DONE".equals(rs.getString(1))) return "배송이 완료된 주문만 후기를 쓸 수 있어요.";
            if (rs.getBoolean(2)) return "이미 후기를 작성한 상품이에요.";
            return null;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    public void insert(ReviewBean r) {
        String sql = "INSERT INTO review (product_no, member_id, order_no, rating, content) VALUES (?,?,?,?,?)";
        Connection con = null; PreparedStatement ps = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, r.getProductNo());
            ps.setString(2, r.getMemberId());
            ps.setInt(3, r.getOrderNo());
            ps.setInt(4, r.getRating());
            ps.setString(5, r.getContent());
            ps.executeUpdate();
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps);
        }
    }

    /** 작성 가능한 후기 수 (배송 완료 주문의 상품 중 후기가 없는 것) */
    public int countWritable(String memberId) {
        String sql = "SELECT COUNT(*) FROM orders o JOIN order_item oi ON oi.order_no = o.order_no "
                + " WHERE o.member_id = ? AND o.status = 'DONE' "
                + "   AND NOT EXISTS (SELECT 1 FROM review r WHERE r.order_no = o.order_no AND r.product_no = oi.product_no)";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setString(1, memberId);
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }
}
