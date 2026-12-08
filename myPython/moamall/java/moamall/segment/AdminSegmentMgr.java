package moamall.segment;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import moamall.common.AIClient;
import moamall.common.DBConnectionMgr;

/** 관리자: 세그먼트 실행 요청(AI 서버) · 실행 이력 · 결과 조회 · 쿠폰 일괄 발급 */
public class AdminSegmentMgr {

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();
    private String lastError = "";

    public String getLastError() { return lastError; }

    // ───────── AI 서버 호출 ─────────

    /** 세그먼트 계산 요청 → 새 run_id (실패하면 0, 이유는 getLastError) */
    public int runSegment(int k) {
        String body = AIClient.post("/segment/run?k=" + k, 120);   // 계산은 수 초, 넉넉히 2분
        if (body == null) { lastError = AIClient.getLastError(); return 0; }
        if (!body.contains("\"ok\":true")) {
            String err = AIClient.jsonStr(body, "error");
            lastError = "세그먼트 계산 실패: " + (err == null ? body : err);
            return 0;
        }
        return AIClient.jsonInt(body, "run_id");
    }

    /** k 비교(엘보우) 결과 JSON 그대로 (화면 JS가 그림을 그림). 실패하면 null */
    public String elbowJson(int kmin, int kmax) {
        String body = AIClient.post("/segment/elbow?kmin=" + kmin + "&kmax=" + kmax, 60);
        lastError = AIClient.getLastError();
        return body;
    }

    // ───────── 조회 ─────────

    public List<SegmentRunBean> getRuns(int limit) {
        List<SegmentRunBean> list = new ArrayList<>();
        String sql = "SELECT r.*, (SELECT COALESCE(SUM(member_cnt), 0) FROM segment_profile p WHERE p.run_id = r.run_id) AS member_cnt "
                + "FROM segment_run r ORDER BY r.run_id DESC LIMIT ?";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, limit);
            rs = ps.executeQuery();
            while (rs.next()) list.add(toRun(rs));
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    public SegmentRunBean getRun(int runId) {
        for (SegmentRunBean r : getRuns(1000)) if (r.getRunId() == runId) return r;
        return null;
    }

    /** 가장 최근 DONE 실행 번호 (없으면 0) */
    public int getLatestDoneRunId() {
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT COALESCE(MAX(run_id), 0) FROM segment_run WHERE status = 'DONE'");
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** 세그먼트 요약 + 이 실행으로 발급한 쿠폰 수 */
    public List<SegmentProfileBean> getProfiles(int runId) {
        List<SegmentProfileBean> list = new ArrayList<>();
        String sql = "SELECT p.*, c.coupon_name, "
                + "       (SELECT COUNT(*) FROM coupon_issue ci WHERE ci.run_id = p.run_id AND ci.coupon_id = c.coupon_id) AS issued_cnt "
                + "  FROM segment_profile p LEFT JOIN coupon c ON c.seg_code = p.seg_code AND c.status = 'ON' "
                + " WHERE p.run_id = ? ORDER BY FIELD(p.seg_code, 'VIP', 'NORMAL', 'BARGAIN', 'NEW', 'CHURN'), p.cluster_no";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, runId);
            rs = ps.executeQuery();
            while (rs.next()) {
                SegmentProfileBean p = new SegmentProfileBean();
                p.setRunId(rs.getInt("run_id"));
                p.setClusterNo(rs.getInt("cluster_no"));
                p.setSegCode(rs.getString("seg_code"));
                p.setSegName(rs.getString("seg_name"));
                p.setMemberCnt(rs.getInt("member_cnt"));
                p.setAvgRecency(rs.getDouble("avg_recency"));
                p.setAvgFrequency(rs.getDouble("avg_frequency"));
                p.setAvgMonetary(rs.getDouble("avg_monetary"));
                p.setAvgAmount(rs.getDouble("avg_amount"));
                p.setAvgCoupon(rs.getDouble("avg_discount"));
                p.setAvgTenure(rs.getDouble("avg_tenure"));
                p.setMessage(rs.getString("message"));
                p.setCouponName(rs.getString("coupon_name"));
                p.setIssuedCnt(rs.getInt("issued_cnt"));
                list.add(p);
            }
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** PCA 좌표 → JSON 배열 [[pc1, pc2, 군집], …] (산점도용) */
    public String getPointsJson(int runId) {
        StringBuilder sb = new StringBuilder("[");
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT pc1, pc2, cluster_no FROM customer_segment WHERE run_id = ?");
            ps.setInt(1, runId);
            rs = ps.executeQuery();
            boolean first = true;
            while (rs.next()) {
                if (!first) sb.append(',');
                sb.append('[').append(rs.getDouble(1)).append(',').append(rs.getDouble(2)).append(',').append(rs.getInt(3)).append(']');
                first = false;
            }
            return sb.append(']').toString();
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /**
     * 세그먼트별 고객 목록 + 구매 요약
     * @return 각 행: 아이디, 이름, 구, 주문 수, 총 구매액, 마지막 주문일, 쿠폰 사용 비율(%)
     */
    public List<Map<String, Object>> getCustomers(int runId, int clusterNo, int start, int cnt) {
        List<Map<String, Object>> list = new ArrayList<>();
        String sql = "SELECT m.member_id, m.name, m.gu, COUNT(o.order_no) cnt, COALESCE(SUM(o.total_amount), 0) amt, "
                + "       MAX(o.order_date) last_order, ROUND(COALESCE(AVG(o.coupon_issue_no IS NOT NULL), 0) * 100) cpn "
                + "  FROM customer_segment cs JOIN member m ON m.member_id = cs.member_id "
                + "  LEFT JOIN orders o ON o.member_id = m.member_id AND o.status <> 'CANCEL' "
                + " WHERE cs.run_id = ? AND (? < 0 OR cs.cluster_no = ?) "
                + " GROUP BY m.member_id, m.name, m.gu ORDER BY amt DESC LIMIT ?, ?";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, runId);
            ps.setInt(2, clusterNo);
            ps.setInt(3, clusterNo);
            ps.setInt(4, start);
            ps.setInt(5, cnt);
            rs = ps.executeQuery();
            while (rs.next()) {
                Map<String, Object> row = new LinkedHashMap<>();
                row.put("id", rs.getString("member_id"));
                row.put("name", rs.getString("name"));
                row.put("gu", rs.getString("gu"));
                row.put("cnt", rs.getInt("cnt"));
                row.put("amt", rs.getLong("amt"));
                Timestamp t = rs.getTimestamp("last_order");
                row.put("last", t == null ? null : t.toLocalDateTime().toLocalDate());
                row.put("cpn", rs.getInt("cpn"));
                list.add(row);
            }
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    public int countCustomers(int runId, int clusterNo) {
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT COUNT(*) FROM customer_segment WHERE run_id = ? AND (? < 0 OR cluster_no = ?)");
            ps.setInt(1, runId);
            ps.setInt(2, clusterNo);
            ps.setInt(3, clusterNo);
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    // ───────── 쿠폰 일괄 발급 ─────────

    /**
     * 세그먼트 전용 쿠폰을 그 세그먼트의 모든 회원에게 발급 (같은 실행 · 같은 쿠폰은 한 번만)
     * @return 새로 발급한 장수
     */
    public int issueCoupons(int runId, String segCode) {
        String sql = "INSERT INTO coupon_issue (coupon_id, member_id, run_id, expire_at) "
                + "SELECT c.coupon_id, cs.member_id, cs.run_id, DATE_ADD(NOW(), INTERVAL c.valid_days DAY) "
                + "  FROM customer_segment cs "
                + "  JOIN segment_profile sp ON sp.run_id = cs.run_id AND sp.cluster_no = cs.cluster_no "
                + "  JOIN coupon c ON c.seg_code = sp.seg_code AND c.status = 'ON' "
                + "  JOIN member m ON m.member_id = cs.member_id AND m.status = 'ACTIVE' "
                + " WHERE cs.run_id = ? AND sp.seg_code = ? "
                + "   AND NOT EXISTS (SELECT 1 FROM coupon_issue ci "
                + "                    WHERE ci.coupon_id = c.coupon_id AND ci.member_id = cs.member_id AND ci.run_id = cs.run_id)";
        Connection con = null; PreparedStatement ps = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, runId);
            ps.setString(2, segCode);
            return ps.executeUpdate();
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps);
        }
    }

    private SegmentRunBean toRun(ResultSet rs) throws SQLException {
        SegmentRunBean r = new SegmentRunBean();
        r.setRunId(rs.getInt("run_id"));
        r.setK(rs.getInt("k"));
        r.setTargetType(rs.getString("target_type"));
        r.setInertia(rs.getDouble("inertia"));
        r.setSilhouette(rs.getDouble("silhouette"));
        r.setExplainedRatio(rs.getDouble("explained_ratio"));
        r.setStatus(rs.getString("status"));
        r.setErrorMsg(rs.getString("error_msg"));
        r.setRunAt(rs.getTimestamp("run_at").toLocalDateTime());
        r.setMemberCnt(rs.getInt("member_cnt"));
        return r;
    }
}
