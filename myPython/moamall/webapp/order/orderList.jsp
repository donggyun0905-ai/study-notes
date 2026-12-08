<%@ page pageEncoding="UTF-8" %>
<%-- U10 주문 내역 : period(1m·3m·6m·1y) · page --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="../inc/loginCheck.jsp" %>
<%
    String pageTitle = "주문 내역", menu = "마이", mySide = "order";
    final int PER_PAGE = 10;
    String period = MUtil.nvl(request.getParameter("period"), "3m");
    LocalDate to = LocalDate.now();
    LocalDate from = "1m".equals(period) ? to.minusMonths(1) : "6m".equals(period) ? to.minusMonths(6)
                   : "1y".equals(period) ? to.minusYears(1) : to.minusMonths(3);
    int pageNo = Math.max(1, MUtil.toInt(request.getParameter("page"), 1));
    OrderMgr mgr = new OrderMgr();
    int total = mgr.getCount(idKey, from, to);
    List<OrderBean> list = mgr.getList(idKey, from, to, (pageNo - 1) * PER_PAGE, PER_PAGE);
    String[][] periods = {{"1m", "1개월"}, {"3m", "3개월"}, {"6m", "6개월"}, {"1y", "1년"}};
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap mylayout">
  <%@ include file="../inc/mySide.jsp" %>
  <div class="body">
    <h1 style="font-size:24px;margin:0">주문 내역</h1>
    <!-- 1. 기간 조회 -->
    <div style="margin:12px 0;display:flex;gap:6px;align-items:center;flex-wrap:wrap">
      <% for (String[] pd : periods) { %><a class="chip <%= pd[0].equals(period) ? "on" : "" %>" href="?period=<%= pd[0] %>"><%= pd[1] %></a><% } %>
      <span class="small"><%= MUtil.ymd(from) %> ~ <%= MUtil.ymd(to) %> · <%= total %>건</span>
    </div>

    <% if (list.isEmpty()) { %>
      <div class="empty"><b>이 기간에 주문한 내역이 없어요</b><a class="btn p" href="<%= ctx %>/product/productList.jsp?cat=1">생수 보러 가기</a></div>
    <% } %>

    <% for (OrderBean o : list) { OrderItemBean first = o.getItems().isEmpty() ? null : o.getItems().get(0); %>
    <section class="box ocard">
      <div class="head"><b><%= MUtil.ymd(o.getOrderDate()) %> <span class="small">주문 번호 <%= o.getOrderNo() %></span></b>
        <a class="small" href="<%= ctx %>/order/orderDetail.jsp?no=<%= o.getOrderNo() %>">상세 보기 ›</a></div>
      <div class="line">
        <% if (first != null) { %><img src="<%= ctx %>/images/product/<%= MUtil.h(first.getImage()) %>" alt=""><% } %>
        <div style="flex:1">
          <span class="badge <%= "PAID".equals(o.getStatus()) ? "b-paid" : "CANCEL".equals(o.getStatus()) ? "b-cancel" : "b-sub" %>"><%= MUtil.orderStatus(o.getStatus()) %><%= o.isSubscribe() ? " · 정기배송" : "" %></span>
          <div style="font-weight:700;margin-top:3px"><%= MUtil.h(o.getTitle()) %></div>
          <div class="small"><%= MUtil.won(o.getPayAmount()) %>원<%= o.getDiscountAmount() > 0 ? " · 할인 " + MUtil.won(o.getDiscountAmount()) + "원" : "" %></div>
        </div>
        <div class="acts">
          <% if ("PAID".equals(o.getStatus())) { %>
            <!-- 2. 결제 완료: 취소 -->
            <form method="post" action="<%= ctx %>/order/orderCancelProc.jsp" class="cancelForm"><input type="hidden" name="no" value="<%= o.getOrderNo() %>">
              <button class="btn sm g block">주문 취소</button></form>
          <% } %>
          <% if ("DONE".equals(o.getStatus())) {   // 3. 배송 완료: 후기 · 다시 담기
               OrderItemBean target = null;
               for (OrderItemBean it : o.getItems()) if (!it.isReviewed()) { target = it; break; } %>
            <% if (target != null) { %><a class="btn sm p" href="<%= ctx %>/reviewForm.jsp?order=<%= o.getOrderNo() %>&no=<%= target.getProductNo() %>">후기 쓰기</a>
            <% } else { %><span class="btn sm g x">후기 작성 완료</span><% } %>
          <% } %>
          <% if (!"PAID".equals(o.getStatus())) { %><button class="btn sm reorder" data-items="<% for (OrderItemBean it : o.getItems()) { %><%= it.getProductNo() %>:<%= it.getQty() %>,<% } %>">다시 담기</button><% } %>
        </div>
      </div>
    </section>
    <% } %>
    <%= list.isEmpty() ? "" : pager("?period=" + period + "&page=", pageNo, total, PER_PAGE) %>
  </div>
</main>
<%@ include file="../inc/bottom.jsp" %>
<script>
document.querySelectorAll(".cancelForm").forEach(f => f.onsubmit = e => {
  e.preventDefault();
  ask("주문을 취소할까요? 사용한 쿠폰은 만료 전이면 돌려드려요.", () => f.submit());
});
// 다시 담기: 판매 중인 상품만 같은 수량으로 장바구니에
document.querySelectorAll(".reorder").forEach(b => b.onclick = async () => {
  let ok = 0;
  for (const s of b.dataset.items.split(",").filter(Boolean)) {
    const [no, qty] = s.split(":");
    const r = await postJson(`${CTX}/order/cartProc.jsp`, { mode: "add", no, qty, ajax: 1 });
    if (r.ok) { ok++; document.querySelectorAll("[data-cart-count]").forEach(el => el.textContent = r.count); }
  }
  toast(ok ? `${ok}개 상품을 장바구니에 담았어요.<a href="${CTX}/order/cart.jsp">장바구니 보기</a>` : "지금은 판매하지 않는 상품이에요.");
});
</script>
</body>
</html>
