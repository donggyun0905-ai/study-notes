<%@ page pageEncoding="UTF-8" %>
<%-- U13 후기 작성 : order · no --%>
<%@ include file="inc/common.jsp" %>
<%@ include file="inc/loginCheck.jsp" %>
<%
    String pageTitle = "후기 쓰기", menu = "마이";
    int orderNo = MUtil.toInt(request.getParameter("order"), 0);
    int productNo = MUtil.toInt(request.getParameter("no"), 0);
    String deny = new ReviewMgr().checkWritable(idKey, orderNo, productNo);   // null이면 작성 가능
    OrderBean o = new OrderMgr().getOrder(idKey, orderNo);
    OrderItemBean item = null;
    if (o != null) for (OrderItemBean it : o.getItems()) if (it.getProductNo() == productNo) item = it;
%>
<%@ include file="inc/top.jsp" %>
<main style="background:#F7F2F5;padding:30px 0">
  <% if (deny != null || item == null) { %>
    <div class="box empty" style="width:620px;max-width:calc(100% - 32px);margin:0 auto"><b><%= MUtil.h(deny == null ? "후기를 쓸 수 없는 주문입니다." : deny) %></b>
      <a class="btn" href="<%= ctx %>/order/orderList.jsp">주문 내역</a></div>
  <% } else { %>
  <form class="box" method="post" action="<%= ctx %>/reviewProc.jsp" id="rvForm" data-once style="width:620px;max-width:calc(100% - 32px);margin:0 auto;padding:26px 30px">
    <input type="hidden" name="order" value="<%= orderNo %>"><input type="hidden" name="no" value="<%= productNo %>">
    <h1 style="font-size:22px;margin:0">후기 쓰기</h1>
    <!-- 1. 대상 상품 -->
    <div style="display:flex;gap:14px;align-items:center;margin-top:12px;padding:12px;background:#FBF6F9;border-radius:10px">
      <img src="<%= ctx %>/images/product/<%= MUtil.h(item.getImage()) %>" style="width:64px;border-radius:8px" alt="">
      <div><b><%= MUtil.h(item.getName()) %></b><div class="small"><%= MUtil.ymd(o.getOrderDate()) %> 주문 <%= o.getOrderNo() %><%= o.isSubscribe() ? " · 정기배송" : "" %></div></div>
    </div>
    <!-- 2. 별점 (CSS만으로: 오른쪽부터 배치해 앞의 별까지 색칠) -->
    <div style="text-align:center;margin:18px 0">
      <div style="font-weight:700">상품은 어떠셨나요?</div>
      <div class="stars-in">
        <% for (int s = 5; s >= 1; s--) { %><input type="radio" name="rating" id="s<%= s %>" value="<%= s %>" <%= s == 5 ? "checked" : "" %>><label for="s<%= s %>">★</label><% } %>
      </div>
      <div class="small" id="ratingText">5점 · 최고예요</div>
    </div>
    <!-- 3. 내용 -->
    <textarea class="inp" name="content" id="content" rows="6" maxlength="1000" required placeholder="상품을 써 보신 경험을 들려주세요."></textarea>
    <div style="display:flex;justify-content:space-between" class="small"><span>10자 이상 · 개인정보(연락처 · 주소)는 쓰지 말아 주세요</span><span id="cnt">0 / 1,000</span></div>
    <!-- 4. 등록 -->
    <div style="display:flex;gap:8px;margin-top:16px">
      <a class="btn lg g" style="flex:1" href="<%= ctx %>/order/orderList.jsp">취소</a><button class="btn p lg" style="flex:2" type="submit">후기 등록</button>
    </div>
  </form>
  <% } %>
</main>
<%@ include file="inc/bottom.jsp" %>
<script>
const words = ["", "별로예요", "그저 그래요", "괜찮아요", "좋아요", "최고예요"];
document.querySelectorAll("[name=rating]").forEach(r => r.onchange = () => document.getElementById("ratingText").textContent = `${r.value}점 · ${words[r.value]}`);
const c = document.getElementById("content");
c?.addEventListener("input", () => document.getElementById("cnt").textContent = `${c.value.length} / 1,000`);
document.getElementById("rvForm")?.addEventListener("submit", e => {
  if (c.value.trim().length < 10) { e.preventDefault(); e.stopImmediatePropagation(); toast("후기는 10자 이상 써 주세요."); }
}, true);
</script>
</body>
</html>
