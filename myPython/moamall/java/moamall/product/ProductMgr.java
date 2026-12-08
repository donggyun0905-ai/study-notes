package moamall.product;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import moamall.common.DBConnectionMgr;

/** 상품: 목록(필터·정렬·페이징) · 상세 · 베스트 · 자주 사는 상품 */
public class ProductMgr {

    private final DBConnectionMgr pool = DBConnectionMgr.getInstance();

    /** 공통 SELECT: 상품 + 카테고리명 + 후기 평균/개수 + 최근 30일 판매량 */
    private static final String BASE =
            "SELECT p.*, c.name AS category_name, "
          + "       COALESCE(r.avg_rating, 0) AS avg_rating, COALESCE(r.cnt, 0) AS review_cnt, "
          + "       COALESCE(s.sold, 0) AS sold_qty "
          + "  FROM product p "
          + "  JOIN category c ON c.category_id = p.category_id "
          + "  LEFT JOIN (SELECT product_no, AVG(rating) avg_rating, COUNT(*) cnt FROM review GROUP BY product_no) r "
          + "         ON r.product_no = p.product_no "
          + "  LEFT JOIN (SELECT oi.product_no, SUM(oi.qty) sold FROM order_item oi "
          + "               JOIN orders o ON o.order_no = oi.order_no "
          + "              WHERE o.status <> 'CANCEL' AND o.order_date >= DATE_SUB(NOW(), INTERVAL 30 DAY) "
          + "              GROUP BY oi.product_no) s ON s.product_no = p.product_no ";

    /** 목록 검색 조건 */
    public static class Cond {
        public int cat;          // 0 = 전체
        public int vol = -1;     // -1 = 전체, 0 = 혼합 세트, 그 외 ml
        public boolean subOnly;  // 정기배송 가능만
        public String q;         // 검색어
        public String sort = "popular"; // popular · price · unit · rate · new
    }

    /** WHERE 절과 파라미터를 함께 만든다 (값은 모두 ? 로 바인딩) */
    private String where(Cond c, List<Object> params) {
        StringBuilder w = new StringBuilder(" WHERE p.status IN ('ON','SOLDOUT') ");
        if (c.cat > 0) { w.append(" AND p.category_id = ? "); params.add(c.cat); }
        if (c.vol >= 0) { w.append(" AND p.volume_ml = ? "); params.add(c.vol); }
        if (c.subOnly) w.append(" AND p.subscribe_yn = 'Y' ");
        if (c.q != null && !c.q.isBlank()) {
            // "2l 12" → 이름에 '2l'과 '12'가 모두 들어간 상품
            for (String word : c.q.trim().split("\\s+")) {
                w.append(" AND LOWER(p.name) LIKE ? ");
                params.add("%" + word.toLowerCase() + "%");
            }
        }
        return w.toString();
    }

    private String orderBy(String sort) {
        switch (sort == null ? "" : sort) {
            case "price": return " ORDER BY p.sale_price, p.product_no ";
            case "unit":  return " ORDER BY (p.volume_ml = 0 OR p.name LIKE '%+%'), p.sale_price / p.pack_qty, p.product_no ";
            case "rate":  return " ORDER BY (p.price - p.sale_price) / p.price DESC, p.product_no ";
            case "new":   return " ORDER BY p.reg_date DESC, p.product_no DESC ";
            default:      return " ORDER BY sold_qty DESC, review_cnt DESC, p.product_no ";
        }
    }

    public List<ProductBean> getList(Cond c, int start, int cnt) {
        List<Object> params = new ArrayList<>();
        String sql = BASE + where(c, params) + orderBy(c.sort) + " LIMIT ?, ?";
        params.add(start);
        params.add(cnt);
        return query(sql, params);
    }

    public int getCount(Cond c) {
        List<Object> params = new ArrayList<>();
        String sql = "SELECT COUNT(*) FROM product p" + where(c, params);
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            bind(ps, params);
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** 카테고리 안의 용량별 상품 수 (용량 필터 칩) : 용량(ml) → 개수, 용량 순 */
    public Map<Integer, Integer> getVolumeCounts(int cat) {
        Map<Integer, Integer> map = new LinkedHashMap<>();
        String sql = "SELECT volume_ml, COUNT(*) FROM product WHERE category_id = ? AND status IN ('ON','SOLDOUT') "
                + "GROUP BY volume_ml ORDER BY volume_ml = 0, volume_ml";
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            ps.setInt(1, cat);
            rs = ps.executeQuery();
            while (rs.next()) map.put(rs.getInt(1), rs.getInt(2));
            return map;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    /** 카테고리 목록 : 번호 → 이름 */
    public Map<Integer, String> getCategories() {
        Map<Integer, String> map = new LinkedHashMap<>();
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement("SELECT category_id, name FROM category ORDER BY sort_no");
            rs = ps.executeQuery();
            while (rs.next()) map.put(rs.getInt(1), rs.getString(2));
            return map;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    public ProductBean getProduct(int no) {
        List<ProductBean> list = query(BASE + " WHERE p.product_no = ? AND p.status <> 'OFF'", List.of(no));
        return list.isEmpty() ? null : list.get(0);
    }

    /** 베스트: 최근 30일 판매량 순, 판매가 없으면 할인율 순 (품절 제외) */
    public List<ProductBean> getBest(int n) {
        return query(BASE + " WHERE p.status = 'ON' AND p.stock > 0 "
                + " ORDER BY sold_qty DESC, (p.price - p.sale_price) / p.price DESC, p.product_no LIMIT ?", List.of(n));
    }

    /** 베스트 순위 (10위 안이면 순위, 아니면 0) */
    public int getBestRank(int productNo) {
        List<ProductBean> best = getBest(10);
        for (int i = 0; i < best.size(); i++) {
            if (best.get(i).getProductNo() == productNo && best.get(i).getSoldQty() > 0) return i + 1;
        }
        return 0;
    }

    /** 자주 사는 상품: 최근 6개월 주문 횟수 상위 (판매 중만) */
    public List<ProductBean> getFavorites(String memberId, int n) {
        String sql = BASE + " JOIN (SELECT oi.product_no, COUNT(*) times FROM order_item oi "
                + "              JOIN orders o ON o.order_no = oi.order_no "
                + "             WHERE o.member_id = ? AND o.status <> 'CANCEL' "
                + "               AND o.order_date >= DATE_SUB(NOW(), INTERVAL 6 MONTH) "
                + "             GROUP BY oi.product_no) f ON f.product_no = p.product_no "
                + " WHERE p.status = 'ON' ORDER BY f.times DESC, p.product_no LIMIT ?";
        return query(sql, List.of(memberId, n));
    }

    /** 같은 카테고리 · 같은 용량의 다른 묶음 상품 (상세 썸네일) */
    public List<ProductBean> getSiblings(ProductBean p, int n) {
        return query(BASE + " WHERE p.category_id = ? AND p.volume_ml = ? AND p.product_no <> ? AND p.status IN ('ON','SOLDOUT') "
                + " ORDER BY p.pack_qty LIMIT ?", List.of(p.getCategoryId(), p.getVolumeMl(), p.getProductNo(), n));
    }

    /** 무료배송까지 남은 금액 이상인 상품 중 가장 싼 것 (장바구니 추천) */
    public ProductBean getFillUp(int remain) {
        List<ProductBean> list = query(BASE + " WHERE p.status = 'ON' AND p.stock > 0 AND p.sale_price >= ? "
                + " AND p.category_id IN (1, 2) ORDER BY p.sale_price, sold_qty DESC LIMIT 1", List.of(remain));
        return list.isEmpty() ? null : list.get(0);
    }

    // ── 내부 도우미 ──
    private List<ProductBean> query(String sql, List<?> params) {
        List<ProductBean> list = new ArrayList<>();
        Connection con = null; PreparedStatement ps = null; ResultSet rs = null;
        try {
            con = pool.getConnection();
            ps = con.prepareStatement(sql);
            bind(ps, params);
            rs = ps.executeQuery();
            while (rs.next()) list.add(toBean(rs));
            return list;
        } catch (SQLException e) {
            throw new RuntimeException(e);
        } finally {
            pool.freeConnection(con, ps, rs);
        }
    }

    static void bind(PreparedStatement ps, List<?> params) throws SQLException {
        for (int i = 0; i < params.size(); i++) ps.setObject(i + 1, params.get(i));
    }

    static ProductBean toBean(ResultSet rs) throws SQLException {
        ProductBean p = new ProductBean();
        p.setProductNo(rs.getInt("product_no"));
        p.setCategoryId(rs.getInt("category_id"));
        p.setCategoryName(rs.getString("category_name"));
        p.setName(rs.getString("name"));
        p.setVolumeMl(rs.getInt("volume_ml"));
        p.setPackQty(rs.getInt("pack_qty"));
        p.setPrice(rs.getInt("price"));
        p.setSalePrice(rs.getInt("sale_price"));
        p.setStock(rs.getInt("stock"));
        p.setImage(rs.getString("image"));
        p.setDescription(rs.getString("description"));
        p.setSubscribeYn(rs.getString("subscribe_yn"));
        p.setStatus(rs.getString("status"));
        p.setAvgRating(rs.getDouble("avg_rating"));
        p.setReviewCnt(rs.getInt("review_cnt"));
        p.setSoldQty(rs.getInt("sold_qty"));
        return p;
    }
}
