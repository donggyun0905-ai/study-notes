package moamall.order;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.sql.Timestamp;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import moamall.common.DBConnectionMgr;
import moamall.common.MUtil;
import moamall.coupon.CouponBean;
import moamall.coupon.CouponMgr;

/** 주문: 금액 계산 · 주문 저장(트랜잭션) · 조회 · 취소 */
public class OrderMgr {

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    /** 주문 요청 (orderProc.jsp가 채움) */
    public static class Request {
        public String memberId;
        public List<int[]> items = new ArrayList<>();      // {상품 번호, 수량}
        public List<Integer> cartNos = new ArrayList<>();  // 주문 후 지울 장바구니 번호
        public int couponIssueNo;                          // 0 = 쿠폰 없음
        public String payMethod, receiver, receiverPhone, address, requestMsg;
    }

    /** 금액 계산 결과 */
    public static class Amount {
        public int goods, discount, fee, pay;
    }

    /** 결제 금액 = 상품 금액 - 할인 + 배송비 (배송비는 할인 전 상품 금액 기준) */
    public static Amount calc(int goods, CouponBean coupon) {
        Amount a = new Amount();
        a.goods = goods;
        a.fee = MUtil.deliveryFee(goods);
        a.discount = coupon == null ? 0 : coupon.discountFor(goods, a.fee);
        a.pay = goods - a.discount + a.fee;
        return a;
    }

    /**
     * 주문 저장: 재고 확인 → 금액 재계산 → orders · order_item 저장 → 재고 차감 → 쿠폰 사용 → 장바구니 삭제
     * 하나라도 실패하면 전부 취소(롤백)
     * @return 새 주문 번호
     * @throws OrderException 품절 · 재고 부족 · 쿠폰 조건 미달
     */
    public int createOrder(Request req) {
        Connection con = null;
        try {
            con = pool.getConnection();
            con.setAutoCommit(false);

            // 1) 상품을 잠그고(FOR UPDATE) DB 가격으로 다시 계산 — 화면에서 넘어온 금액은 믿지 않음
            List<OrderItemBean> items = new ArrayList<>();
            int goods = 0;
            for (int[] it : req.items) {
                OrderItemBean item = lockProduct(con, it[0], it[1]);
                items.add(item);
                goods += item.getAmount();
            }
            if (items.isEmpty()) throw new OrderException("주문할 상품이 없어요.");

            // 2) 쿠폰 확인
            CouponBean coupon = null;
            if (req.couponIssueNo > 0) {
                coupon = CouponMgr.lockAvailable(con, req.memberId, req.couponIssueNo);
                if (coupon == null) throw new OrderException("사용할 수 없는 쿠폰이에요. 쿠폰을 다시 선택해 주세요.");
                if (goods < coupon.getMinAmount())
                    throw new OrderException(MUtil.won(coupon.getMinAmount()) + "원 이상 구매 시 쓸 수 있는 쿠폰이에요.");
            }
            Amount a = calc(goods, coupon);

            // 3) 저장
            int orderNo = insertOrder(con, req.memberId, "NORMAL", null, items, a,
                    coupon == null ? null : coupon.getIssueNo(),
                    req.payMethod, req.receiver, req.receiverPhone, req.address, req.requestMsg);

            // 4) 쿠폰 사용 처리
            if (coupon != null) {
                try (PreparedStatement ps = con.prepareStatement(
                        "UPDATE coupon_issue SET used_yn = 'Y', used_order_no = ? WHERE issue_no = ?")) {
                    ps.setInt(1, orderNo);
                    ps.setInt(2, coupon.getIssueNo());
                    ps.executeUpdate();
                }
            }

            // 5) 장바구니에서 주문한 상품 삭제
            if (!req.cartNos.isEmpty()) {
                String marks = String.join(",", Collections.nCopies(req.cartNos.size(), "?"));
                try (PreparedStatement ps = con.prepareStatement(
                        "DELETE FROM cart WHERE member_id = ? AND cart_no IN (" + marks + ")")) {
                    ps.setString(1, req.memberId);
                    for (int i = 0; i < req.cartNos.size(); i++) ps.setInt(i + 2, req.cartNos.get(i));
                    ps.executeUpdate();
                }
            }
            con.commit();
            return orderNo;
        } catch (OrderException e) {
            pool.rollback(con);
            throw e;
        } catch (SQLException e) {
            pool.rollback(con);
            throw new RuntimeException("주문 저장 중 오류", e);
        } finally {
            pool.freeConnection(con, null);
        }
    }

    /** 상품 행을 잠그고 판매 상태 · 재고 확인 후 주문 상품 생성 */
    public static OrderItemBean lockProduct(Connection con, int productNo, int qty) throws SQLException {
        try (PreparedStatement ps = con.prepareStatement(
                "SELECT name, sale_price, stock, status FROM product WHERE product_no = ? FOR UPDATE")) {
            ps.setInt(1, productNo);
            try (ResultSet rs = ps.executeQuery()) {
                if (!rs.next() || !"ON".equals(rs.getString("status")) || rs.getInt("stock") <= 0)
                    throw new OrderException("주문하시는 동안 품절된 상품이 있어요. 장바구니를 확인해 주세요.");
                if (qty < 1 || qty > rs.getInt("stock"))
                    throw new OrderException(rs.getString("name") + "의 남은 수량은 " + rs.getInt("stock") + "개예요.");
                return new OrderItemBean(productNo, rs.getString("name"), qty, rs.getInt("sale_price"));
            }
        }
    }

    /** orders · order_item 저장 + 재고 차감 (정기배송 주문에서도 사용) */
    public static int insertOrder(Connection con, String memberId, String type, Integer subNo, List<OrderItemBean> items,
                                  Amount a, Integer couponIssueNo, String payMethod, String receiver, String phone,
                                  String address, String msg) throws SQLException {
        int orderNo;
        String sql = "INSERT INTO orders (member_id, order_type, sub_no, total_amount, discount_amount, delivery_fee, "
                + "pay_amount, coupon_issue_no, pay_method, receiver, receiver_phone, address, request_msg) "
                + "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)";
        try (PreparedStatement ps = con.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
            ps.setString(1, memberId);
            ps.setString(2, type);
            ps.setObject(3, subNo);
            ps.setInt(4, a.goods);
            ps.setInt(5, a.discount);
            ps.setInt(6, a.fee);
            ps.setInt(7, a.pay);
            ps.setObject(8, couponIssueNo);
            ps.setString(9, payMethod);
            ps.setString(10, receiver);
            ps.setString(11, phone);
            ps.setString(12, address);
            ps.setString(13, msg);
            ps.executeUpdate();
            try (ResultSet keys = ps.getGeneratedKeys()) {
                keys.next();
                orderNo = keys.getInt(1);
            }
        }
        try (PreparedStatement item = con.prepareStatement(
                "INSERT INTO order_item (order_no, product_no, qty, unit_price, amount) VALUES (?,?,?,?,?)");
             PreparedStatement stock = con.prepareStatement(
                "UPDATE product SET stock = stock - ?, status = IF(stock = 0, 'SOLDOUT', status) WHERE product_no = ?")) {
            for (OrderItemBean it : items) {
                item.setInt(1, orderNo);
                item.setInt(2, it.getProductNo());
                item.setInt(3, it.getQty());
                item.setInt(4, it.getUnitPrice());
                item.setInt(5, it.getAmount());
                item.addBatch();
                stock.setInt(1, it.getQty());
                stock.setInt(2, it.getProductNo());
                stock.addBatch();
            }
            item.executeBatch();
            stock.executeBatch();
        }
        return orderNo;
    }

    /** 본인 주문 한 건 (+ 주문 상품) — 다른 회원 주문이면 null */
    public OrderBean getOrder(String memberId, int orderNo) {
        String sql = "SELECT o.*, c.coupon_name FROM orders o "
                + "  LEFT JOIN coupon_issue ci ON ci.issue_no = o.coupon_issue_no "
                + "  LEFT JOIN coupon c ON c.coupon_id = ci.coupon_id "
                + " WHERE o.order_no = ? AND o.member_id = ?";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, orderNo);
            ps.setString(2, memberId);
            rs = ps.executeQuery();
            if (!rs.next()) return null;
            OrderBean o = toBean(rs);
            o.setCouponName(rs.getString("coupon_name"));
            o.setItems(getItems(con, List.of(orderNo)));
            return o;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** 기간별 주문 목록 (최신순) */
    public List<OrderBean> getList(String memberId, LocalDate from, LocalDate to, int start, int cnt) {
        String sql = "SELECT * FROM orders WHERE member_id = ? AND order_date >= ? AND order_date < ? "
                + "ORDER BY order_date DESC, order_no DESC LIMIT ?, ?";
        return list(sql, memberId, from, to.plusDays(1), start, cnt);
    }

    public int getCount(String memberId, LocalDate from, LocalDate to) {
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT COUNT(*) FROM orders WHERE member_id = ? AND order_date >= ? AND order_date < ?");
            ps.setString(1, memberId);
            ps.setObject(2, from.atStartOfDay());
            ps.setObject(3, to.plusDays(1).atStartOfDay());
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** 최근 주문 n건 (마이페이지) */
    public List<OrderBean> getRecent(String memberId, int n) {
        return list("SELECT * FROM orders WHERE member_id = ? ORDER BY order_date DESC, order_no DESC LIMIT ?", memberId, n);
    }

    /** 정기배송 회차 기록 */
    public List<OrderBean> getBySub(String memberId, int subNo) {
        return list("SELECT * FROM orders WHERE member_id = ? AND sub_no = ? ORDER BY order_date DESC", memberId, subNo);
    }

    public int countByStatus(String memberId, String status) {
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT COUNT(*) FROM orders WHERE member_id = ? AND status = ?");
            ps.setString(1, memberId);
            ps.setString(2, status);
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /**
     * 주문 취소: 결제 완료(PAID)만 가능 → 재고 복구 · 쿠폰 복구(만료 전)
     * @return null이면 성공, 아니면 안내 문구
     */
    public String cancel(String memberId, int orderNo) {
        Connection con = null;
        try {
            con = pool.getConnection();
            con.setAutoCommit(false);
            String status;
            Integer issueNo;
            try (PreparedStatement ps = con.prepareStatement(
                    "SELECT status, coupon_issue_no FROM orders WHERE order_no = ? AND member_id = ? FOR UPDATE")) {
                ps.setInt(1, orderNo);
                ps.setString(2, memberId);
                try (ResultSet rs = ps.executeQuery()) {
                    if (!rs.next()) { con.rollback(); return "주문을 찾을 수 없어요."; }
                    status = rs.getString(1);
                    int n = rs.getInt(2);
                    issueNo = rs.wasNull() ? null : n;
                }
            }
            if (!"PAID".equals(status)) { con.rollback(); return "결제 완료 상태의 주문만 취소할 수 있어요."; }
            try (PreparedStatement ps = con.prepareStatement("UPDATE orders SET status = 'CANCEL' WHERE order_no = ?")) {
                ps.setInt(1, orderNo);
                ps.executeUpdate();
            }
            try (PreparedStatement ps = con.prepareStatement(
                    "UPDATE product p JOIN order_item oi ON oi.product_no = p.product_no "
                  + "SET p.stock = p.stock + oi.qty, p.status = IF(p.status = 'SOLDOUT', 'ON', p.status) WHERE oi.order_no = ?")) {
                ps.setInt(1, orderNo);
                ps.executeUpdate();
            }
            if (issueNo != null) {
                try (PreparedStatement ps = con.prepareStatement(
                        "UPDATE coupon_issue SET used_yn = 'N', used_order_no = NULL WHERE issue_no = ? AND expire_at >= NOW()")) {
                    ps.setInt(1, issueNo);
                    ps.executeUpdate();
                }
            }
            con.commit();
            return null;
        } catch (SQLException e) {
            pool.rollback(con);
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, null);
        }
    }

    // ── 내부 도우미 ──
    private List<OrderBean> list(String sql, Object... params) {
        List<OrderBean> list = new ArrayList<>();
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            for (int i = 0; i < params.length; i++) {
                Object p = params[i];
                ps.setObject(i + 1, p instanceof LocalDate ? ((LocalDate) p).atStartOfDay() : p);
            }
            rs = ps.executeQuery();
            List<Integer> nos = new ArrayList<>();
            while (rs.next()) {
                OrderBean o = toBean(rs);
                list.add(o);
                nos.add(o.getOrderNo());
            }
            // 주문 상품을 한 번에 읽어 각 주문에 나눠 담음 (N+1 쿼리 방지)
            List<OrderItemBean> items = getItems(con, nos);
            for (OrderBean o : list)
                for (OrderItemBean it : items)
                    if (it.getOrderNo() == o.getOrderNo()) o.getItems().add(it);
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    private List<OrderItemBean> getItems(Connection con, List<Integer> orderNos) throws SQLException {
        List<OrderItemBean> list = new ArrayList<>();
        if (orderNos.isEmpty()) return list;
        String marks = String.join(",", Collections.nCopies(orderNos.size(), "?"));
        String sql = "SELECT oi.*, p.name, p.image, "
                + "       EXISTS(SELECT 1 FROM review r WHERE r.order_no = oi.order_no AND r.product_no = oi.product_no) AS reviewed "
                + "  FROM order_item oi JOIN product p ON p.product_no = oi.product_no "
                + " WHERE oi.order_no IN (" + marks + ") ORDER BY oi.item_no";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            for (int i = 0; i < orderNos.size(); i++) ps.setInt(i + 1, orderNos.get(i));
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    OrderItemBean it = new OrderItemBean();
                    it.setItemNo(rs.getInt("item_no"));
                    it.setOrderNo(rs.getInt("order_no"));
                    it.setProductNo(rs.getInt("product_no"));
                    it.setQty(rs.getInt("qty"));
                    it.setUnitPrice(rs.getInt("unit_price"));
                    it.setAmount(rs.getInt("amount"));
                    it.setName(rs.getString("name"));
                    it.setImage(rs.getString("image"));
                    it.setReviewed(rs.getBoolean("reviewed"));
                    list.add(it);
                }
            }
        }
        return list;
    }

    private OrderBean toBean(ResultSet rs) throws SQLException {
        OrderBean o = new OrderBean();
        o.setOrderNo(rs.getInt("order_no"));
        o.setMemberId(rs.getString("member_id"));
        Timestamp t = rs.getTimestamp("order_date");
        o.setOrderDate(t.toLocalDateTime());
        o.setOrderType(rs.getString("order_type"));
        int sub = rs.getInt("sub_no");
        o.setSubNo(rs.wasNull() ? null : sub);
        o.setTotalAmount(rs.getInt("total_amount"));
        o.setDiscountAmount(rs.getInt("discount_amount"));
        o.setDeliveryFee(rs.getInt("delivery_fee"));
        o.setPayAmount(rs.getInt("pay_amount"));
        int ci = rs.getInt("coupon_issue_no");
        o.setCouponIssueNo(rs.wasNull() ? null : ci);
        o.setPayMethod(rs.getString("pay_method"));
        o.setReceiver(rs.getString("receiver"));
        o.setReceiverPhone(rs.getString("receiver_phone"));
        o.setAddress(rs.getString("address"));
        o.setRequestMsg(rs.getString("request_msg"));
        o.setStatus(rs.getString("status"));
        return o;
    }
}
