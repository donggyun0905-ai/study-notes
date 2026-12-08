<%@ page pageEncoding="UTF-8" %>
<%-- U10 주문 상세 : no --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="../inc/loginCheck.jsp" %>
<%
    String pageTitle = "주문 상세", menu = "마이", mySide = "order";
    OrderBean o = new OrderMgr().getOrder(idKey, MUtil.toInt(request.getParameter("no"), 0));
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap mylayout">
  <%@ include file="../inc/mySide.jsp" %>
  <div class="body">
  <% if (o == null) { %>
    <div class="empty"><b>주문을 찾을 수 없어요</b><a class="btn" href="<%= ctx %>/order/orderList.jsp">주문 내역</a></div>
  <% } else { %>
    <h1 style="font-size:24px;margin:0">주문 상세 <span class="small">주문 번호 <%= o.getOrderNo() %> · <%= MUtil.ymd(o.getOrderDate()) %></span></h1>
    <p><span class="badge <%= "CANCEL".equals(o.getStatus()) ? "b-cancel" : "b-paid" %>"><%= MUtil.orderStatus(o.getStatus()) %></span>
      <% if (o.isSubscribe()) { %> <a class="small" href="<%= ctx %>/subscribeList.jsp" style="color:var(--ok)">정기배송 주문 · 정기배송 관리 ›</a><% } %></p>
    <table class="tbl">
      <tr><th colspan="2">상품</th><th>판매가</th><th>수량</th><th>금액</th><th>후기</th></tr>
      <% for (OrderItemBean it : o.getItems()) { %>
      <tr><td style="width:80px"><img src="<%= ctx %>/images/product/<%= MUtil.h(it.getImage()) %>" style="width:64px;border-radius:6px" alt=""></td>
        <td class="l"><a href="<%= ctx %>/product/productDetail.jsp?no=<%= it.getProductNo() %>"><%= MUtil.h(it.getName()) %></a></td>
        <td><%= MUtil.won(it.getUnitPrice()) %>원</td><td><%= it.getQty() %></td><td><b><%= MUtil.won(it.getAmount()) %>원</b></td>
        <td><% if (it.isReviewed()) { %>작성 완료<% } else if ("DONE".equals(o.getStatus())) { %>
          <a class="btn sm p" href="<%= ctx %>/reviewForm.jsp?order=<%= o.getOrderNo() %>&no=<%= it.getProductNo() %>">후기 쓰기</a><% } else { %>-<% } %></td></tr>
      <% } %>
    </table>
    <div class="two" style="margin-top:16px">
      <section class="box left" style="line-height:2">
        <b>배송지</b><br><%= MUtil.h(o.getReceiver()) %> · <%= MUtil.h(o.getReceiverPhone()) %><br><%= MUtil.h(o.getAddress()) %><br>
        <span class="small">요청사항: <%= MUtil.h(MUtil.nvl(o.getRequestMsg(), "없음")) %></span>
      </section>
      <section class="box right sum" style="position:static">
        <div class="row"><span>상품 금액</span><b><%= MUtil.won(o.getTotalAmount()) %>원</b></div>
        <div class="row"><span><%= o.isSubscribe() ? "정기배송 할인" : "쿠폰 할인" %><%= o.getCouponName() != null ? " (" + MUtil.h(o.getCouponName()) + ")" : "" %></span><b style="color:var(--sale)">−<%= MUtil.won(o.getDiscountAmount()) %>원</b></div>
        <div class="row"><span>배송비</span><b><%= MUtil.won(o.getDeliveryFee()) %>원</b></div>
        <div class="row tot"><span>결제 금액</span><b><%= MUtil.won(o.getPayAmount()) %>원</b></div>
        <div class="small"><%= MUtil.payMethod(o.getPayMethod()) %></div>
      </section>
    </div>
    <p style="margin-top:16px"><a class="btn" href="<%= ctx %>/order/orderList.jsp">목록으로</a></p>
  <% } %>
  </div>
</main>
<%@ include file="../inc/bottom.jsp" %>
</body>
</html>
