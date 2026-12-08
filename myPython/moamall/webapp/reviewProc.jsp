<%@ page pageEncoding="UTF-8" %>
<%-- 후기 등록 처리 --%>
<%@ include file="inc/common.jsp" %>
<%@ include file="inc/loginCheck.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/order/orderList.jsp"); return; }
    ReviewMgr mgr = new ReviewMgr();
    ReviewBean r = new ReviewBean();
    r.setMemberId(idKey);
    r.setOrderNo(MUtil.toInt(request.getParameter("order"), 0));
    r.setProductNo(MUtil.toInt(request.getParameter("no"), 0));
    r.setRating(Math.max(1, Math.min(5, MUtil.toInt(request.getParameter("rating"), 5))));
    r.setContent(MUtil.nvl(request.getParameter("content"), "").trim());

    String err = mgr.checkWritable(idKey, r.getOrderNo(), r.getProductNo());   // 구매자 · 배송 완료 · 미작성 다시 확인
    if (err == null && (r.getContent().length() < 10 || r.getContent().length() > 1000)) err = "후기는 10~1,000자로 써 주세요.";
    if (err == null) {
        mgr.insert(r);
        session.setAttribute("flash", "후기를 남겨 주셔서 감사해요.");
    } else {
        session.setAttribute("flash", err);
    }
    response.sendRedirect(ctx + "/order/orderList.jsp");
%>
