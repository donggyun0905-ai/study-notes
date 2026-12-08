<%@ page pageEncoding="UTF-8" %>
<%-- U12 쿠폰함 : tab = able · used · expired --%>
<%@ include file="inc/common.jsp" %>
<%@ include file="inc/loginCheck.jsp" %>
<%
    String pageTitle = "쿠폰함", menu = "마이", mySide = "coupon";
    String tab = MUtil.nvl(request.getParameter("tab"), "able");
    if (!tab.matches("able|used|expired")) tab = "able";
    CouponMgr mgr = new CouponMgr();
    List<CouponBean> list = mgr.getList(idKey, tab);
    String[][] tabs = {{"able", "사용 가능"}, {"used", "사용 완료"}, {"expired", "기간 만료"}};
%>
<%@ include file="inc/top.jsp" %>
<main class="wrap mylayout">
  <%@ include file="inc/mySide.jsp" %>
  <div class="body">
    <h1 style="font-size:24px;margin:0">쿠폰함</h1>
    <!-- 1. 탭 -->
    <nav class="ptabs"><% for (String[] t : tabs) { %>
      <a class="<%= t[0].equals(tab) ? "on" : "" %>" href="?tab=<%= t[0] %>"><%= t[1] %> <%= mgr.count(idKey, t[0]) %></a><% } %></nav>

    <% if (list.isEmpty()) { %><div class="empty"><b>해당하는 쿠폰이 없어요</b></div><% } %>
    <div class="cpns">
    <% for (CouponBean c : list) { boolean able = "able".equals(tab); long left = c.getDaysLeft(); %>
      <div class="cpn <%= able ? "" : "used" %>">
        <div class="l <%= "FREESHIP".equals(c.getDiscountType()) ? "free" : "" %>"><b><%= c.getBigText() %></b><%= "RATE".equals(c.getDiscountType()) ? "할인" : "" %></div>
        <div class="r">
          <!-- 2. 세그먼트 전용 표시 -->
          <% if (c.getSegCode() != null) { %><span class="seg <%= c.getSegCode() %>" style="font-size:11.5px"><%= "VIP".equals(c.getSegCode()) ? "★ " : "" %><%= MUtil.segLabel(c.getSegCode()) %> 전용</span>
          <% } else { %><span class="badge b-paid">전체 회원</span><% } %>
          <div style="font-weight:800;margin-top:4px"><%= MUtil.h(c.getCouponName()) %></div>
          <div class="small"><%= c.getMinAmount() > 0 ? MUtil.won(c.getMinAmount()) + "원 이상 구매 시" : "금액 조건 없음" %> · 정기배송 제외</div>
          <!-- 3. 만료 안내 -->
          <% if (able) { %>
            <div style="font-weight:700;font-size:13px;margin-top:4px;color:<%= left <= 7 ? "var(--sale)" : "#5a4d53" %>">
              <%= MUtil.ymd(c.getExpireAt()) %>까지 (<%= left %>일 남음<%= left <= 7 ? " · 곧 만료" : "" %>)</div>
          <% } else if ("used".equals(tab)) { %>
            <div class="small">사용 완료 · 주문 <%= c.getUsedOrderNo() %></div>
          <% } else { %>
            <div class="small"><%= MUtil.ymd(c.getExpireAt()) %> 만료</div>
          <% } %>
        </div>
      </div>
    <% } %>
    </div>
    <!-- 4. 안내 -->
    <div class="freeship" style="margin-top:16px"><b>쿠폰 안내</b> · 한 주문에 쿠폰 1장 · 주문을 취소하면 만료 전 쿠폰은 돌려드려요 · 세그먼트 전용 쿠폰은 등급에 맞춰 발급돼요</div>
  </div>
</main>
<%@ include file="inc/bottom.jsp" %>
</body>
</html>
