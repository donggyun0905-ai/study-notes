<%@ page pageEncoding="UTF-8" %>
<%-- U07 주문 완료 : no --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="../inc/loginCheck.jsp" %>
<%
    String pageTitle = "주문 완료", menu = "";
    OrderBean o = new OrderMgr().getOrder(idKey, MUtil.toInt(request.getParameter("no"), 0));   // 본인 주문만
    // 정기배송 제안: 이 주문에서 정기배송이 되는 첫 상품 (이미 정기배송 중이면 숨김)
    ProductBean suggest = null;
    if (o != null && !o.isSubscribe()) {
        SubscriptionMgr smgr = new SubscriptionMgr();
        for (OrderItemBean it : o.getItems()) {
            ProductBean p = new ProductMgr().getProduct(it.getProductNo());
            if (p != null && p.isSubscribable() && !smgr.isSubscribing(idKey, p.getProductNo())) { suggest = p; break; }
        }
    }
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap" style="text-align:center;padding-top:30px">
<% if (o == null) { %>
  <div class="empty"><b>주문을 찾을 수 없어요</b><a class="btn" href="<%= ctx %>/order/orderList.jsp">주문 내역</a></div>
<% } else { %>
  <!-- 1. 완료 안내 -->
  <div style="width:84px;height:84px;border-radius:50%;background:var(--b);color:#fff;font-size:44px;line-height:84px;margin:0 auto">✓</div>
  <h1 style="font-size:26px;margin:12px 0 0">주문이 완료되었어요</h1>
  <p class="small"><%= MUtil.h(nameKey) %>님, 모아몰을 이용해 주셔서 감사합니다.</p>

  <!-- 2. 주문 요약 -->
  <div class="box" style="width:640px;max-width:100%;margin:22px auto 0;text-align:left;line-height:2.1">
    <div style="display:flex;justify-content:space-between"><span class="small">주문 번호</span><b><%= o.getOrderNo() %></b></div>
    <div style="display:flex;justify-content:space-between"><span class="small">주문 상품</span><span><%= MUtil.h(o.getTitle()) %></span></div>
    <div style="display:flex;justify-content:space-between"><span class="small">결제 금액</span><b style="color:var(--b);font-size:20px"><%= MUtil.won(o.getPayAmount()) %>원</b></div>
    <div style="display:flex;justify-content:space-between"><span class="small">결제 수단</span><span><%= MUtil.payMethod(o.getPayMethod()) %></span></div>
    <div style="display:flex;justify-content:space-between;gap:20px"><span class="small">배송지</span><span style="text-align:right"><%= MUtil.h(o.getAddress()) %></span></div>
    <div style="display:flex;justify-content:space-between"><span class="small">도착 예정</span><b style="color:var(--ok)"><%= MUtil.md(MUtil.arrivalDate(o.getOrderDate())) %></b></div>
  </div>

  <!-- 3. 정기배송 제안 -->
  <% if (suggest != null) { %>
  <a href="<%= ctx %>/subscribe.jsp?no=<%= suggest.getProductNo() %>&qty=1&cycle=2" class="box" style="display:block;width:640px;max-width:100%;margin:16px auto 0;text-align:left;background:#F3FAF7;border-color:#9ED5C3">
    <b style="color:var(--ok)">🔁 매번 주문하기 번거로우세요?</b>
    <div class="small"><%= MUtil.h(suggest.getName()) %>을(를) 2주마다 정기배송으로 받으면 1개 <%= MUtil.won(suggest.getSubscribePrice()) %>원 (5% 할인) ›</div>
  </a>
  <% } %>

  <!-- 4. 이동 -->
  <div style="margin-top:20px"><a class="btn lg" href="<%= ctx %>/order/orderList.jsp">주문 내역 보기</a> &nbsp; <a class="btn p lg" href="<%= ctx %>/index.jsp">쇼핑 계속하기</a></div>
<% } %>
</main>
<%@ include file="../inc/bottom.jsp" %>
</body>
</html>
