<%-- 모든 화면이 맨 위에서 포함하는 공통 설정 (정적 include: 변수와 함수를 함께 씀) --%>
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" errorPage="/moamall/error.jsp" isELIgnored="true"
    import="java.util.*, java.time.*, moamall.common.*, moamall.member.*, moamall.product.*, moamall.cart.*,
            moamall.order.*, moamall.coupon.*, moamall.subscription.*, moamall.review.*, moamall.segment.*" %>
<%
    request.setCharacterEncoding("UTF-8");                       // POST 한글 깨짐 방지
    String ctx = request.getContextPath();          // 예: /myapp/moamall
    String idKey = (String) session.getAttribute("idKey");       // 로그인 아이디 (없으면 null)
    String nameKey = (String) session.getAttribute("nameKey");   // 로그인 이름
%>
<%!
    /** 상품 카드 HTML (메인 · 목록에서 공통 사용) */
    String card(String ctx, ProductBean p, int rank) {
        StringBuilder sb = new StringBuilder();
        sb.append("<div class='card").append(p.isSoldout() ? " out" : "").append("'>")
          .append("<div class='im'><a href='").append(ctx).append("/product/productDetail.jsp?no=").append(p.getProductNo()).append("'>")
          .append("<img src='").append(ctx).append("/images/product/").append(MUtil.h(p.getImage())).append("' alt='")
          .append(MUtil.h(p.getName())).append("' loading='lazy'></a>");
        if (rank > 0) sb.append("<span class='rank'>").append(rank).append("</span>");
        if (!p.isSoldout()) sb.append("<button class='cart' title='장바구니 담기' data-add-cart='").append(p.getProductNo()).append("'>＋</button>");
        sb.append("</div><a href='").append(ctx).append("/product/productDetail.jsp?no=").append(p.getProductNo()).append("'>")
          .append("<div class='nm'>").append(MUtil.h(p.getName())).append("</div><div>");
        if (p.getRate() > 0) sb.append("<span class='rate'>").append(p.getRate()).append("%</span>");
        sb.append("<span class='sale'>").append(MUtil.won(p.getSalePrice())).append("원</span>");
        if (p.getRate() > 0) sb.append("<span class='org'>").append(MUtil.won(p.getPrice())).append("원</span>");
        sb.append("</div><div class='per'>").append(p.getUnitText()).append("</div><div class='meta'>");
        if ("Y".equals(p.getSubscribeYn())) sb.append("<span class='badge b-sub'>정기배송</span>");
        if (p.getReviewCnt() > 0)
            sb.append("<span class='star'>★</span>").append(String.format("%.1f", p.getAvgRating()))
              .append(" (").append(p.getReviewCnt()).append(")");
        sb.append("</div></a></div>");
        return sb.toString();
    }

    /** 페이지 번호 (10개 묶음). url은 "page="로 끝나야 함 */
    String pager(String url, int page, int totalCnt, int perPage) {
        int last = Math.max(1, (totalCnt + perPage - 1) / perPage);
        int from = (page - 1) / 10 * 10 + 1, to = Math.min(last, from + 9);
        StringBuilder sb = new StringBuilder("<div class='pager'>");
        if (from > 1) sb.append("<a href='").append(url).append(from - 1).append("'>‹</a>");
        for (int i = from; i <= to; i++) {
            if (i == page) sb.append("<b>").append(i).append("</b>");
            else sb.append("<a href='").append(url).append(i).append("'>").append(i).append("</a>");
        }
        if (to < last) sb.append("<a href='").append(url).append(to + 1).append("'>›</a>");
        return sb.append("</div>").toString();
    }

    /** POST가 아니면 true (처리 JSP 첫 줄에서 사용) */
    boolean notPost(jakarta.servlet.http.HttpServletRequest req) {
        return !"POST".equalsIgnoreCase(req.getMethod());
    }

    /** 다른 사이트로 보내는 주소는 막음 (로그인 후 돌아갈 주소 검사) */
    String safeReturn(jakarta.servlet.http.HttpServletRequest req, String url, String def) {
        String base = req.getContextPath() + "/moamall/";
        return (url != null && url.startsWith(base) && url.indexOf("//") < 0) ? url : def;
    }
%>
