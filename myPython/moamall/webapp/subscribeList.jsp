<%@ page pageEncoding="UTF-8" %>
<%-- U11 정기배송 관리 : status = ACTIVE · PAUSE · CANCEL --%>
<%@ include file="inc/common.jsp" %>
<%@ include file="inc/loginCheck.jsp" %>
<%
    String pageTitle = "정기배송 관리", menu = "마이", mySide = "sub";
    String status = MUtil.nvl(request.getParameter("status"), "ACTIVE");
    if (!status.matches("ACTIVE|PAUSE|CANCEL")) status = "ACTIVE";
    SubscriptionMgr mgr = new SubscriptionMgr();
    OrderMgr omgr = new OrderMgr();
    List<SubscriptionBean> list = mgr.getList(idKey, status);
    String[][] tabs = {{"ACTIVE", "이용 중"}, {"PAUSE", "일시정지"}, {"CANCEL", "해지"}};
%>
<%@ include file="inc/top.jsp" %>
<main class="wrap mylayout">
  <%@ include file="inc/mySide.jsp" %>
  <div class="body">
    <h1 style="font-size:24px;margin:0">정기배송 관리</h1>
    <!-- 1. 상태 탭 -->
    <nav class="ptabs"><% for (String[] t : tabs) { %>
      <a class="<%= t[0].equals(status) ? "on" : "" %>" href="?status=<%= t[0] %>"><%= t[1] %> <%= mgr.count(idKey, t[0]) %></a><% } %></nav>

    <% if (list.isEmpty()) { %>
      <div class="empty"><b><%= "ACTIVE".equals(status) ? "이용 중인 정기배송이 없어요" : "해당하는 정기배송이 없어요" %></b>
        <a class="btn p" href="<%= ctx %>/product/productList.jsp?sub=Y">정기배송 상품 보기</a></div>
    <% } %>

    <% for (SubscriptionBean s : list) { List<OrderBean> history = omgr.getBySub(idKey, s.getSubNo()); %>
    <!-- 2. 정기배송 카드 -->
    <section class="box" style="margin-top:14px">
      <div style="display:flex;gap:16px;align-items:center;flex-wrap:wrap">
        <img src="<%= ctx %>/images/product/<%= MUtil.h(s.getImage()) %>" style="width:96px;border-radius:8px" alt="">
        <div style="flex:1">
          <span class="badge <%= "ACTIVE".equals(s.getStatus()) ? "b-sub" : "b-cancel" %>"><%= s.getStatusText() %></span>
          <div style="font-size:18px;font-weight:800;margin-top:3px"><%= MUtil.h(s.getProductName()) %> × <%= s.getQty() %></div>
          <div class="small"><%= s.getCycleWeeks() %>주마다 · 회당 <%= MUtil.won(s.getPayPerDelivery()) %>원 (<%= s.getDiscountRate() %>% 할인) · 시작 <%= MUtil.ymd(s.getStartDate()) %>
            <%= s.getEndDate() != null ? " · 해지 " + MUtil.ymd(s.getEndDate()) : "" %></div>
        </div>
        <% if ("ACTIVE".equals(s.getStatus())) { %>
          <div style="text-align:right"><div class="small">다음 배송</div><div style="font-size:22px;font-weight:800;color:var(--ok)"><%= MUtil.md(s.getNextDate()) %></div></div>
        <% } %>
      </div>

      <!-- 3. 관리 버튼 (모두 POST) -->
      <% if (!"CANCEL".equals(s.getStatus())) { %>
      <form method="post" action="<%= ctx %>/subscribeProc.jsp" class="subAct" style="display:flex;gap:8px;margin-top:14px;padding-top:12px;border-top:1px solid #f0e6eb;flex-wrap:wrap;align-items:center">
        <input type="hidden" name="subNo" value="<%= s.getSubNo() %>"><input type="hidden" name="tab" value="<%= status %>">
        <input type="hidden" name="mode"><input type="hidden" name="reason">
        <% if ("ACTIVE".equals(s.getStatus())) { %>
          <select class="inp" name="cycle" style="width:auto;height:32px;padding:2px 8px" <%= s.isChangeable() ? "" : "disabled" %>>
            <% for (int c : new int[]{1, 2, 4}) { %><option value="<%= c %>" <%= c == s.getCycleWeeks() ? "selected" : "" %>><%= c %>주마다</option><% } %></select>
          <input class="inp" name="qty" type="number" min="1" max="20" value="<%= s.getQty() %>" style="width:70px;height:32px" <%= s.isChangeable() ? "" : "disabled" %>>
          <button class="btn sm" data-mode="change" <%= s.isChangeable() ? "" : "disabled" %>>주기 · 수량 변경</button>
          <button class="btn sm" data-mode="skip" <%= s.isChangeable() ? "" : "disabled" %>>이번 회차 건너뛰기</button>
          <span style="flex:1"></span>
          <button class="btn sm g" data-mode="pause">일시정지</button>
        <% } else { %>
          <span style="flex:1"></span><button class="btn sm p" data-mode="resume">다시 시작</button>
        <% } %>
        <button class="btn sm g" style="color:var(--sale);border-color:#f3b9cc" data-mode="cancel">해지</button>
      </form>
      <% if ("ACTIVE".equals(s.getStatus()) && !s.isChangeable()) { %><p class="small" style="margin:6px 0 0">배송 3일 전부터는 준비 중이라 변경 · 건너뛰기를 할 수 없어요.</p><% } %>
      <% } %>

      <!-- 4. 배송 기록 -->
      <div style="margin-top:12px;background:var(--g1);border-radius:8px;padding:10px 14px;font-size:13px">
        <b>배송 기록</b> &nbsp;
        <% if (history.isEmpty()) { %>아직 없어요<% } %>
        <% for (int i = 0; i < history.size(); i++) { OrderBean h = history.get(i); %>
          <a href="<%= ctx %>/order/orderDetail.jsp?no=<%= h.getOrderNo() %>"><%= history.size() - i %>회차 <%= h.getOrderDate().getMonthValue() %>/<%= h.getOrderDate().getDayOfMonth() %> <%= MUtil.orderStatus(h.getStatus()) %></a><%= i < history.size() - 1 ? " · " : "" %>
        <% } %>
      </div>
    </section>
    <% } %>
  </div>
</main>
<%@ include file="inc/bottom.jsp" %>
<script>
// 버튼마다 mode를 넣어 제출. 일시정지 · 해지는 한 번 더 확인
const reasons = ["가격이 부담돼요", "주기가 맞지 않아요", "다른 곳에서 사요", "기타"];
document.querySelectorAll(".subAct [data-mode]").forEach(b => b.onclick = e => {
  e.preventDefault();
  const f = b.form, mode = b.dataset.mode;
  f.mode.value = mode;
  if (mode === "pause") ask("정기배송을 일시정지할까요? 다시 시작하면 그날부터 주기가 다시 계산돼요.", () => f.submit());
  else if (mode === "cancel") {
    ask(`정기배송을 해지할까요?<br><select id="why" class="inp" style="margin-top:10px">${reasons.map(r => `<option>${r}</option>`).join("")}</select>`,
        () => { f.reason.value = document.getElementById("why")?.value || ""; f.submit(); });
  } else f.submit();
});
</script>
</body>
</html>
