package moamall.segment;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

import moamall.common.DBConnectionMgr;

/**
 * 세그먼트 조회 (사용자 화면용 · 읽기 전용)
 * 계산은 Python AI 서버(segment_engine.py)가 하고, JSP는 가장 최근 DONE 실행 결과만 읽는다
 */
public class SegmentMgr {

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    /** 회원의 최근 세그먼트. 아직 결과가 없으면 null */
    public SegmentBean getMySegment(String memberId) {
        if (memberId == null) return null;
        String sql = "SELECT sp.seg_code, sp.seg_name, sp.message, r.run_id, r.run_at "
                + "  FROM customer_segment cs "
                + "  JOIN segment_profile sp ON sp.run_id = cs.run_id AND sp.cluster_no = cs.cluster_no "
                + "  JOIN segment_run r ON r.run_id = cs.run_id "
                + " WHERE cs.member_id = ? "
                + "   AND cs.run_id = (SELECT MAX(run_id) FROM segment_run WHERE status = 'DONE')";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setString(1, memberId);
            rs = ps.executeQuery();
            if (!rs.next()) return null;
            SegmentBean s = new SegmentBean();
            s.setSegCode(rs.getString("seg_code"));
            s.setSegName(rs.getString("seg_name"));
            s.setMessage(rs.getString("message"));
            s.setRunId(rs.getInt("run_id"));
            s.setRunAt(rs.getTimestamp("run_at").toLocalDateTime());
            return s;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }
}
