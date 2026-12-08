package moamall.cart;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import moamall.common.DBConnectionMgr;
import moamall.product.ProductBean;

/** 장바구니: 목록 · 담기 · 수량 변경 · 삭제 */
public class CartMgr {

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    private static final String SELECT =
            "SELECT ct.cart_no, ct.qty, p.* FROM cart ct JOIN product p ON p.product_no = ct.product_no WHERE ct.member_id = ? ";

    public List<CartBean> getList(String memberId) {
        return query(SELECT + " ORDER BY ct.reg_date, ct.cart_no", memberId, Collections.emptyList());
    }

    /** 선택한 장바구니 번호만 (주문 화면) */
    public List<CartBean> getListByNos(String memberId, List<Integer> cartNos) {
        if (cartNos.isEmpty()) return new ArrayList<>();
        String marks = String.join(",", Collections.nCopies(cartNos.size(), "?"));
        return query(SELECT + " AND ct.cart_no IN (" + marks + ") ORDER BY ct.cart_no", memberId, cartNos);
    }

    public int getCount(String memberId) {
        if (memberId == null) return 0;
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT COUNT(*) FROM cart WHERE member_id = ?");
            ps.setString(1, memberId);
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /**
     * 담기: 같은 상품이 있으면 수량을 더함 (최대 재고 · 99)
     * @return 안내 문구가 필요하면 문자열, 정상이면 null
     */
    public String add(String memberId, int productNo, int qty) {
        String sql = "INSERT INTO cart (member_id, product_no, qty) "
                + "SELECT ?, product_no, LEAST(?, stock, 99) FROM product WHERE product_no = ? AND status = 'ON' AND stock > 0 "
                + "ON DUPLICATE KEY UPDATE qty = LEAST(cart.qty + VALUES(qty), 99)";
        Connection con = null; PreparedStatement ps = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setString(1, memberId);
            ps.setInt(2, Math.max(1, qty));
            ps.setInt(3, productNo);
            return ps.executeUpdate() == 0 ? "품절되었거나 판매하지 않는 상품이에요." : null;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps);
        }
    }

    /** 수량 변경 (1 ~ min(재고, 99)) */
    public void updateQty(String memberId, int cartNo, int qty) {
        String sql = "UPDATE cart ct JOIN product p ON p.product_no = ct.product_no "
                + "SET ct.qty = GREATEST(1, LEAST(?, p.stock, 99)) WHERE ct.cart_no = ? AND ct.member_id = ?";
        update(sql, qty, cartNo, memberId);
    }

    public void delete(String memberId, List<Integer> cartNos) {
        if (cartNos.isEmpty()) return;
        String marks = String.join(",", Collections.nCopies(cartNos.size(), "?"));
        List<Object> params = new ArrayList<>(cartNos);
        params.add(memberId);
        update("DELETE FROM cart WHERE cart_no IN (" + marks + ") AND member_id = ?", params.toArray());
    }

    public void deleteSoldout(String memberId) {
        update("DELETE ct FROM cart ct JOIN product p ON p.product_no = ct.product_no "
                + "WHERE ct.member_id = ? AND (p.status <> 'ON' OR p.stock <= 0)", memberId);
    }

    // ── 내부 도우미 ──
    private void update(String sql, Object... params) {
        Connection con = null; PreparedStatement ps = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            for (int i = 0; i < params.length; i++) ps.setObject(i + 1, params[i]);
            ps.executeUpdate();
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps);
        }
    }

    private List<CartBean> query(String sql, String memberId, List<Integer> extra) {
        List<CartBean> list = new ArrayList<>();
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setString(1, memberId);
            for (int i = 0; i < extra.size(); i++) ps.setInt(i + 2, extra.get(i));
            rs = ps.executeQuery();
            while (rs.next()) {
                CartBean c = new CartBean();
                c.setCartNo(rs.getInt("cart_no"));
                c.setQty(rs.getInt("qty"));
                ProductBean p = new ProductBean();
                p.setProductNo(rs.getInt("product_no"));
                p.setName(rs.getString("name"));
                p.setPrice(rs.getInt("price"));
                p.setSalePrice(rs.getInt("sale_price"));
                p.setStock(rs.getInt("stock"));
                p.setImage(rs.getString("image"));
                p.setStatus(rs.getString("status"));
                p.setPackQty(rs.getInt("pack_qty"));
                p.setVolumeMl(rs.getInt("volume_ml"));
                p.setSubscribeYn(rs.getString("subscribe_yn"));
                c.setProduct(p);
                list.add(c);
            }
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }
}
