<%@ page pageEncoding="UTF-8" %>
<%-- 주문 취소 처리: 결제 완료(PAID)만 → 재고 · 쿠폰 복구 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="../inc/loginCheck.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/order/orderList.jsp"); return; }
    String msg = new OrderMgr().cancel(idKey, MUtil.toInt(request.getParameter("no"), 0));
    session.setAttribute("flash", msg == null ? "주문을 취소했어요." : msg);
    response.sendRedirect(ctx + "/order/orderList.jsp");
%>
