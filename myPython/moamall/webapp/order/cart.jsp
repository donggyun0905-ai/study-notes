<%@ page pageEncoding="UTF-8" %>
<%-- U05 장바구니 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="../inc/loginCheck.jsp" %>
<%
    String pageTitle = "장바구니", menu = "";
    List<CartBean> cart = new CartMgr().getList(idKey);
    String msg = request.getParameter("msg");      // 주문 중 품절 등 안내
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap">
  <div class="page-t">장바구니 <span class="steps"><span class="on">01 장바구니</span>›<span>02 주문/결제</span>›<span>03 주문 완료</span></span></div>
  <% if (msg != null) { %><div class="alert err"><%= MUtil.h(msg) %></div><% } %>

  <% if (cart.isEmpty()) { %>
    <div class="empty"><b>장바구니가 비었어요</b><a class="btn p" href="<%= ctx %>/product/productList.jsp?cat=1">생수 보러 가기</a></div>
  <% } else { %>
  <form method="post" action="<%= ctx %>/order/order.jsp" id="cartForm">
  <div class="two">
    <div class="left">
      <!-- 1. 상품 목록 -->
      <table class="tbl">
        <tr><th style="width:40px"><input type="checkbox" id="chkAll" checked></th><th colspan="2">상품 정보</th><th>수량</th><th>상품 금액</th><th></th></tr>
        <% for (CartBean c : cart) { ProductBean p = c.getProduct(); boolean ok = c.isOrderable(); %>
        <tr class="<%= ok ? "" : "dim" %>" data-price="<%= p.getSalePrice() %>">
          <td><input type="checkbox" name="cartNo" value="<%= c.getCartNo() %>" class="chk" <%= ok ? "checked" : "disabled" %>></td>
          <td style="width:90px"><a href="<%= ctx %>/product/productDetail.jsp?no=<%= p.getProductNo() %>"><img src="<%= ctx %>/images/product/<%= MUtil.h(p.getImage()) %>" style="width:76px;border-radius:8px" alt=""></a></td>
          <td class="l"><b><%= MUtil.h(p.getName()) %></b>
            <div class="small"><%= MUtil.won(p.getSalePrice()) %>원 <% if (p.getRate() > 0) { %><s><%= MUtil.won(p.getPrice()) %>원</s><% } %></div>
            <% if (p.isSoldout()) { %><div class="msg-err" style="font-weight:700">일시품절 — 주문할 수 없어요</div>
            <% } else if (!ok) { %><div class="msg-err">남은 수량은 <%= p.getStock() %>개예요. 수량을 조정해 주세요.</div><% } %></td>
          <td><% if (!p.isSoldout()) { %>
            <span class="qty" data-max="<%= p.getMaxQty() %>"><button type="button" data-minus>−</button><input class="cq" data-cart="<%= c.getCartNo() %>" value="<%= c.getQty() %>"><button type="button" data-plus>＋</button></span>
            <% } else { %><%= c.getQty() %><% } %></td>
          <td><b class="amt"><%= p.isSoldout() ? "—" : MUtil.won(c.getAmount()) + "원" %></b></td>
          <td><a href="#" class="del" data-cart="<%= c.getCartNo() %>" style="color:#b3a5ac" title="삭제">✕</a></td>
        </tr>
        <% } %>
      </table>
      <!-- 2. 삭제 -->
      <div style="margin-top:10px"><button type="button" class="btn sm g" id="delSel">선택 삭제</button>
        <button type="button" class="btn sm g" id="delOut">품절 상품 삭제</button></div>
    </div>

    <!-- 3. 금액 요약 · 4. 무료배송 진행 바 -->
    <div class="right"><div class="box sum">
      <div class="row"><span>상품 금액</span><b id="goods">0원</b></div>
      <div class="row"><span>배송비</span><b id="fee">0원</b></div>
      <div class="freeship" id="freeship"><div id="freeMsg"></div><div class="bar" style="margin-top:6px"><i id="freeBar"></i></div></div>
      <div class="row tot"><span>결제 예정 금액</span><b id="pay">0원</b></div>
      <button class="btn p lg block" style="margin-top:12px" id="orderBtn">주문하기</button>
      <div class="small" style="text-align:center;margin-top:6px">쿠폰은 다음 단계에서 적용할 수 있어요</div>
    </div></div>
  </div>
  </form>
  <% } %>
</main>
<%@ include file="../inc/bottom.jsp" %>
<script>
const FREE = <%= MUtil.FREE_SHIP_MIN %>, FEE = <%= MUtil.DELIVERY_FEE %>;
// 선택한 상품으로 금액 다시 계산
function calc() {
  let goods = 0, cnt = 0;
  document.querySelectorAll(".tbl tr[data-price]").forEach(tr => {
    const chk = tr.querySelector(".chk"), q = tr.querySelector(".cq");
    if (chk.checked && q) { goods += Number(tr.dataset.price) * Number(q.value); cnt++; }
  });
  const fee = goods > 0 && goods < FREE ? FEE : 0;
  document.getElementById("goods").textContent = won(goods) + "원";
  document.getElementById("fee").textContent = won(fee) + "원";
  document.getElementById("pay").textContent = won(goods + fee) + "원";
  document.getElementById("freeMsg").innerHTML = goods >= FREE ? "<b>무료배송</b>이 적용됐어요!" : `<b>${won(FREE - goods)}원</b> 더 담으면 <b>무료배송!</b>`;
  document.getElementById("freeBar").style.width = Math.min(100, goods / FREE * 100) + "%";
  const btn = document.getElementById("orderBtn");
  btn.disabled = cnt === 0;
  btn.textContent = cnt ? `${cnt}개 상품 주문하기` : "상품을 선택해 주세요";
}
document.querySelectorAll(".chk").forEach(c => c.onchange = calc);
document.getElementById("chkAll")?.addEventListener("change", e => document.querySelectorAll(".chk:not(:disabled)").forEach(c => c.checked = e.target.checked) || calc());
// 수량 변경 → 바로 저장 (AJAX)
document.querySelectorAll(".cq").forEach(q => q.addEventListener("change", async () => {
  const tr = q.closest("tr");
  tr.querySelector(".amt").textContent = won(Number(tr.dataset.price) * Number(q.value)) + "원";
  calc();
  await postJson(`${CTX}/order/cartProc.jsp`, { mode: "qty", cartNo: q.dataset.cart, qty: q.value, ajax: 1 });
}));
// 삭제 (확인 레이어)
function del(nos) {
  if (!nos.length) { toast("삭제할 상품을 선택해 주세요."); return; }
  ask("선택한 상품을 삭제할까요?", async () => {
    await postJson(`${CTX}/order/cartProc.jsp`, { mode: "del", cartNo: nos.join(","), ajax: 1 });
    location.reload();
  });
}
document.querySelectorAll(".del").forEach(a => a.onclick = e => { e.preventDefault(); del([a.dataset.cart]); });
document.getElementById("delSel")?.addEventListener("click", () => del([...document.querySelectorAll(".chk:checked")].map(c => c.value)));
document.getElementById("delOut")?.addEventListener("click", () => ask("품절 상품을 모두 삭제할까요?", async () => {
  await postJson(`${CTX}/order/cartProc.jsp`, { mode: "delSoldout", ajax: 1 }); location.reload();
}));
if (document.getElementById("goods")) calc();
</script>
</body>
</html>
