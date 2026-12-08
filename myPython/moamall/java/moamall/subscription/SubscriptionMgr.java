package moamall.subscription;

import java.sql.Connection;
import java.sql.Date;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.DayOfWeek;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import moamall.common.DBConnectionMgr;
import moamall.common.MUtil;
import moamall.member.MemberBean;
import moamall.order.OrderException;
import moamall.order.OrderItemBean;
import moamall.order.OrderMgr;

/** 정기배송: 신청(1회차 주문 포함) · 목록 · 변경 · 건너뛰기 · 일시정지 · 재개 · 해지 */
public class SubscriptionMgr {

    public static final int DISCOUNT_RATE = 5;   // 정기배송 할인율(%)

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    private static final String SELECT =
            "SELECT s.*, p.name, p.image, p.sale_price FROM subscription s JOIN product p ON p.product_no = s.product_no "
          + " WHERE s.member_id = ? ";

    /** 첫 배송일로 고를 수 있는지: 내일 ~ 30일 이내, 일요일 제외 */
    public static boolean isValidStart(LocalDate d) {
        LocalDate today = LocalDate.now();
        return d != null && d.isAfter(today) && !d.isAfter(today.plusDays(30)) && d.getDayOfWeek() != DayOfWeek.SUNDAY;
    }

    /**
     * 정기배송 신청: subscription 저장 + 1회차 주문(order_type = SUBSCRIBE) 생성
     * @return 1회차 주문 번호
     */
    public int create(MemberBean m, int productNo, int qty, int cycleWeeks, LocalDate start) {
        if (cycleWeeks != 1 && cycleWeeks != 2 && cycleWeeks != 4) throw new OrderException("배송 주기를 다시 선택해 주세요.");
        if (qty < 1 || qty > 20) throw new OrderException("수량은 1~20개까지 고를 수 있어요.");
        if (!isValidStart(start)) throw new OrderException("첫 배송일은 내일부터 30일 안(일요일 제외)에서 골라 주세요.");
        Connection con = null;
        try {
            con = pool.getConnection();
            con.setAutoCommit(false);
            // 같은 상품을 이미 정기배송 중인지
            try (PreparedStatement ps = con.prepareStatement(
                    "SELECT 1 FROM subscription WHERE member_id = ? AND product_no = ? AND status <> 'CANCEL'")) {
                ps.setString(1, m.getMemberId());
                ps.setInt(2, productNo);
                try (ResultSet rs = ps.executeQuery()) {
                    if (rs.next()) throw new OrderException("이미 정기배송 중인 상품이에요. 정기배송 관리에서 바꿀 수 있어요.");
                }
            }
            OrderItemBean item = OrderMgr.lockProduct(con, productNo, qty);
            try (PreparedStatement ps = con.prepareStatement("SELECT subscribe_yn FROM product WHERE product_no = ?")) {
                ps.setInt(1, productNo);
                try (ResultSet rs = ps.executeQuery()) {
                    if (!rs.next() || !"Y".equals(rs.getString(1))) throw new OrderException("정기배송을 할 수 없는 상품이에요.");
                }
            }
            int subNo;
            try (PreparedStatement ps = con.prepareStatement(
                    "INSERT INTO subscription (member_id, product_no, qty, cycle_weeks, discount_rate, next_date, start_date) "
                  + "VALUES (?,?,?,?,?,?,?)", Statement.RETURN_GENERATED_KEYS)) {
                ps.setString(1, m.getMemberId());
                ps.setInt(2, productNo);
                ps.setInt(3, qty);
                ps.setInt(4, cycleWeeks);
                ps.setInt(5, DISCOUNT_RATE);
                ps.setDate(6, Date.valueOf(start.plusWeeks(cycleWeeks)));  // 1회차는 지금 주문하므로 다음은 2회차
                ps.setDate(7, Date.valueOf(start));
                ps.executeUpdate();
                try (ResultSet k = ps.getGeneratedKeys()) { k.next(); subNo = k.getInt(1); }
            }
            OrderMgr.Amount a = new OrderMgr.Amount();
            a.goods = item.getAmount();
            a.discount = a.goods * DISCOUNT_RATE / 100;
            a.fee = MUtil.deliveryFee(a.goods);
            a.pay = a.goods - a.discount + a.fee;
            List<OrderItemBean> items = new ArrayList<>();
            items.add(item);
            int orderNo = OrderMgr.insertOrder(con, m.getMemberId(), "SUBSCRIBE", subNo, items, a, null, "CARD",
                    m.getName(), m.getPhone(), m.getFullAddress(), "정기배송 1회차 · 첫 배송일 " + MUtil.ymd(start));
            con.commit();
            return orderNo;
        } catch (OrderException e) {
            pool.rollback(con);
            throw e;
        } catch (SQLException e) {
            pool.rollback(con);
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, null);
        }
    }

    public List<SubscriptionBean> getList(String memberId, String status) {
        return query(SELECT + " AND s.status = ? ORDER BY s.next_date, s.sub_no", memberId, status);
    }

    public int count(String memberId, String status) {
        return getList(memberId, status).size();
    }

    /** 가장 가까운 이용 중 정기배송 (메인 · 마이페이지) */
    public SubscriptionBean getNext(String memberId) {
        List<SubscriptionBean> list = getList(memberId, "ACTIVE");
        return list.isEmpty() ? null : list.get(0);
    }

    public SubscriptionBean get(String memberId, int subNo) {
        List<SubscriptionBean> list = query(SELECT + " AND s.sub_no = ?", memberId, subNo);
        return list.isEmpty() ? null : list.get(0);
    }

    /** 해당 상품을 정기배송 중인지 (상세 화면) */
    public boolean isSubscribing(String memberId, int productNo) {
        return !query(SELECT + " AND s.product_no = ? AND s.status <> 'CANCEL'", memberId, productNo).isEmpty();
    }

    /**
     * 관리 동작 (subscribeList.jsp의 버튼)
     * @return null이면 성공, 아니면 안내 문구
     */
    public String change(String memberId, int subNo, String mode, int cycle, int qty, String reason) {
        SubscriptionBean s = get(memberId, subNo);
        if (s == null) return "정기배송을 찾을 수 없어요.";
        String sql;
        Object[] params;
        switch (mode) {
            case "change":
                if (!s.isChangeable()) return "이미 배송 준비 중이에요. 다음 회차부터 바꿀 수 있어요.";
                if ((cycle != 1 && cycle != 2 && cycle != 4) || qty < 1 || qty > 20) return "주기 또는 수량을 다시 확인해 주세요.";
                sql = "UPDATE subscription SET cycle_weeks = ?, qty = ? WHERE sub_no = ?";
                params = new Object[]{cycle, qty, subNo};
                break;
            case "skip":
                if (!s.isChangeable()) return "이미 배송 준비 중이라 이번 회차는 건너뛸 수 없어요.";
                sql = "UPDATE subscription SET next_date = DATE_ADD(next_date, INTERVAL cycle_weeks WEEK) WHERE sub_no = ?";
                params = new Object[]{subNo};
                break;
            case "pause":
                if (!"ACTIVE".equals(s.getStatus())) return "이용 중인 정기배송만 일시정지할 수 있어요.";
                sql = "UPDATE subscription SET status = 'PAUSE' WHERE sub_no = ?";
                params = new Object[]{subNo};
                break;
            case "resume":
                if (!"PAUSE".equals(s.getStatus())) return "일시정지한 정기배송만 다시 시작할 수 있어요.";
                sql = "UPDATE subscription SET status = 'ACTIVE', next_date = DATE_ADD(CURDATE(), INTERVAL cycle_weeks WEEK) WHERE sub_no = ?";
                params = new Object[]{subNo};
                break;
            case "cancel":
                if ("CANCEL".equals(s.getStatus())) return "이미 해지한 정기배송이에요.";
                // 해지 이유는 서버 로그로 남김 (확장: 컬럼 추가)
                System.out.println("[정기배송 해지] " + memberId + " sub_no=" + subNo + " 이유=" + reason);
                sql = "UPDATE subscription SET status = 'CANCEL', end_date = CURDATE(), next_date = NULL WHERE sub_no = ?";
                params = new Object[]{subNo};
                break;
            default:
                return "잘못된 요청이에요.";
        }
        Connection con = null; PreparedStatement ps = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql + " AND member_id = ?");
            for (int i = 0; i < params.length; i++) ps.setObject(i + 1, params[i]);
            ps.setString(params.length + 1, memberId);
            ps.executeUpdate();
            return null;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps);
        }
    }

    private List<SubscriptionBean> query(String sql, Object... params) {
        List<SubscriptionBean> list = new ArrayList<>();
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            for (int i = 0; i < params.length; i++) ps.setObject(i + 1, params[i]);
            rs = ps.executeQuery();
            while (rs.next()) {
                SubscriptionBean s = new SubscriptionBean();
                s.setSubNo(rs.getInt("sub_no"));
                s.setMemberId(rs.getString("member_id"));
                s.setProductNo(rs.getInt("product_no"));
                s.setProductName(rs.getString("name"));
                s.setImage(rs.getString("image"));
                s.setSalePrice(rs.getInt("sale_price"));
                s.setQty(rs.getInt("qty"));
                s.setCycleWeeks(rs.getInt("cycle_weeks"));
                s.setDiscountRate(rs.getInt("discount_rate"));
                s.setStatus(rs.getString("status"));
                Date nd = rs.getDate("next_date");
                s.setNextDate(nd == null ? null : nd.toLocalDate());
                s.setStartDate(rs.getDate("start_date").toLocalDate());
                Date ed = rs.getDate("end_date");
                s.setEndDate(ed == null ? null : ed.toLocalDate());
                list.add(s);
            }
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }
}
