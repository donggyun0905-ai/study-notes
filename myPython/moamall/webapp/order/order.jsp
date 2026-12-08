<%@ page pageEncoding="UTF-8" %>
<%-- U06 주문 · 결제 : 장바구니(cartNo 여러 개) 또는 바로 구매(no, qty)를 POST로 받음 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="../inc/loginCheck.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/order/cart.jsp"); return; }   // 새로고침 · 주소 직접 입력 방지
    String pageTitle = "주문 / 결제", menu = "";

    // 주문할 상품 목록 만들기 (화면 표시용 — 금액은 orderProc.jsp가 다시 계산)
    List<OrderItemBean> lines = new ArrayList<>();
    List<Integer> cartNos = new ArrayList<>();
    String[] cartParams = request.getParameterValues("cartNo");
    if (cartParams != null) {
        for (String s : cartParams) cartNos.add(MUtil.toInt(s, 0));
        for (CartBean c : new CartMgr().getListByNos(idKey, cartNos)) {
            if (!c.isOrderable()) {
                response.sendRedirect(ctx + "/order/cart.jsp?msg=" + java.net.URLEncoder.encode("주문할 수 없는 상품이 있어요. 수량이나 품절 여부를 확인해 주세요.", "UTF-8"));
                return;
            }
            OrderItemBean it = new OrderItemBean(c.getProduct().getProductNo(), c.getProduct().getName(), c.getQty(), c.getProduct().getSalePrice());
            it.setImage(c.getProduct().getImage());
            lines.add(it);
        }
    } else {
        ProductBean p = new ProductMgr().getProduct(MUtil.toInt(request.getParameter("no"), 0));
        int qty = MUtil.toInt(request.getParameter("qty"), 1);
        if (p == null || p.isSoldout() || qty < 1 || qty > p.getMaxQty()) {
            response.sendRedirect(ctx + "/order/cart.jsp?msg=" + java.net.URLEncoder.encode("주문할 수 없는 상품이에요.", "UTF-8"));
            return;
        }
        OrderItemBean it = new OrderItemBean(p.getProductNo(), p.getName(), qty, p.getSalePrice());
        it.setImage(p.getImage());
        lines.add(it);
    }
    if (lines.isEmpty()) { response.sendRedirect(ctx + "/order/cart.jsp"); return; }

    int goods = 0;
    for (OrderItemBean it : lines) goods += it.getAmount();
    int fee = MUtil.deliveryFee(goods);

    // 쿠폰: 사용 가능한 쿠폰 중 할인이 가장 큰 것을 기본 선택
    List<CouponBean> coupons = new CouponMgr().getAvailable(idKey);
    int bestIssue = 0, bestDiscount = 0;
    for (CouponBean c : coupons) {
        int d = c.discountFor(goods, fee);
        if (d > bestDiscount) { bestDiscount = d; bestIssue = c.getIssueNo(); }
    }
    MemberBean me = new MemberMgr().getMember(idKey);
    String[] msgs = {"문 앞에 놓아 주세요", "경비실에 맡겨 주세요", "배송 전에 연락 주세요", "택배함에 넣어 주세요", "직접 받을게요"};
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap">
  <div class="page-t">주문 / 결제 <span class="steps"><span>01 장바구니</span>›<span class="on">02 주문/결제</span>›<span>03 주문 완료</span></span></div>
  <form method="post" action="<%= ctx %>/order/orderProc.jsp" id="orderForm" data-once>
  <% for (Integer n : cartNos) { %><input type="hidden" name="cartNo" value="<%= n %>"><% } %>
  <% if (cartNos.isEmpty()) { %><input type="hidden" name="no" value="<%= lines.get(0).getProductNo() %>"><input type="hidden" name="qty" value="<%= lines.get(0).getQty() %>"><% } %>
  <div class="two">
    <div class="left">
      <!-- 1. 주문 상품 -->
      <section class="box"><b style="font-size:16px">주문 상품 <%= lines.size() %>개</b>
        <% for (OrderItemBean it : lines) { %>
        <div style="display:flex;gap:12px;align-items:center;margin-top:10px">
          <img src="<%= ctx %>/images/product/<%= MUtil.h(it.getImage()) %>" style="width:56px;border-radius:6px" alt="">
          <span style="flex:1"><%= MUtil.h(it.getName()) %> <span class="small">× <%= it.getQty() %></span></span><b><%= MUtil.won(it.getAmount()) %>원</b>
        </div>
        <% } %>
      </section>

      <!-- 2. 배송지 -->
      <section class="box" style="margin-top:14px"><b style="font-size:16px">배송지</b>
        <label style="margin-left:14px"><input type="radio" name="addrMode" value="member" checked> 회원 정보와 같음</label>
        <label style="margin-left:10px"><input type="radio" name="addrMode" value="new"> 새 배송지</label>
        <div class="form-grid">
          <span class="small">받는 분</span><input class="inp nf" name="receiver" value="<%= MUtil.h(me.getName()) %>" data-def="<%= MUtil.h(me.getName()) %>" required maxlength="30">
          <span class="small">연락처</span><input class="inp nf" name="receiverPhone" value="<%= MUtil.h(me.getPhone()) %>" data-def="<%= MUtil.h(me.getPhone()) %>" required maxlength="15">
          <span class="small">주소</span><input class="inp nf" name="address" value="<%= MUtil.h(me.getFullAddress()) %>" data-def="<%= MUtil.h(me.getFullAddress()) %>" required maxlength="200">
          <span class="small">요청사항</span>
          <select class="inp" name="requestMsg"><% for (String m : msgs) { %><option><%= m %></option><% } %></select>
        </div>
      </section>

      <!-- 3. 쿠폰 -->
      <section class="box" style="margin-top:14px"><b style="font-size:16px">쿠폰</b> <span class="small">사용 가능 <%= coupons.size() %>장 · 1주문 1장</span>
        <% for (CouponBean c : coupons) { int d = c.discountFor(goods, fee); boolean usable = goods >= c.getMinAmount(); %>
        <label class="opt <%= usable ? "" : "dis" %>">
          <input type="radio" name="couponIssueNo" value="<%= c.getIssueNo() %>" data-discount="<%= d %>" <%= c.getIssueNo() == bestIssue ? "checked" : "" %> <%= usable ? "" : "disabled" %>>
          <% if (c.getSegCode() != null) { %><span class="seg <%= c.getSegCode() %>" style="font-size:11px"><%= MUtil.segLabel(c.getSegCode()) %> 전용</span><% } %>
          <b><%= MUtil.h(c.getCouponName()) %></b>
          <span class="small">~<%= c.getExpireAt().getMonthValue() %>/<%= c.getExpireAt().getDayOfMonth() %><%= c.getMinAmount() > 0 ? " · 최소 " + MUtil.won(c.getMinAmount()) + "원" : "" %></span>
          <span class="r" style="color:<%= usable ? "var(--sale)" : "#a99ba2" %>"><%= usable ? "−" + MUtil.won(d) + "원" : MUtil.won(c.getMinAmount()) + "원 이상 구매 시" %></span>
        </label>
        <% } %>
        <label class="opt"><input type="radio" name="couponIssueNo" value="0" data-discount="0" <%= bestIssue == 0 ? "checked" : "" %>> 사용 안 함</label>
      </section>

      <!-- 4. 결제 수단 -->
      <section class="box" style="margin-top:14px"><b style="font-size:16px">결제 수단</b>
        <div class="pays" style="margin-top:4px">
          <label class="opt"><input type="radio" name="payMethod" value="CARD" checked> 신용·체크카드</label>
          <label class="opt"><input type="radio" name="payMethod" value="BANK"> 무통장입금</label>
          <label class="opt"><input type="radio" name="payMethod" value="SIMPLE"> 간편결제</label>
        </div>
        <div class="small" style="margin-top:6px">수업 실습에서는 실제 결제 없이 결제 완료(PAID)로 저장됩니다.</div>
      </section>
    </div>

    <!-- 5. 결제 금액 -->
    <div class="right"><div class="box sum">
      <b style="font-size:16px">결제 금액</b>
      <div class="row" style="margin-top:8px"><span>상품 금액</span><b><%= MUtil.won(goods) %>원</b></div>
      <div class="row"><span>쿠폰 할인</span><b style="color:var(--sale)" id="disc">−0원</b></div>
      <div class="row"><span>배송비</span><b><%= MUtil.won(fee) %>원</b></div>
      <div class="row tot"><span>최종 결제</span><b id="pay"></b></div>
      <label style="display:block;font-size:12.5px;margin:12px 0"><input type="checkbox" id="agree"> 주문 내용을 확인했으며 결제에 동의합니다. (필수)</label>
      <button class="btn d lg block" type="submit" id="payBtn" disabled>결제하기</button>
    </div></div>
  </div>
  </form>
</main>
<%@ include file="../inc/bottom.jsp" %>
<script>
const GOODS = <%= goods %>, FEE = <%= fee %>;
const f = document.getElementById("orderForm");
function calc() {
  const d = Number(f.querySelector("[name=couponIssueNo]:checked")?.dataset.discount || 0);
  const pay = GOODS - d + FEE;
  document.getElementById("disc").textContent = "−" + won(d) + "원";
  document.getElementById("pay").textContent = won(pay) + "원";
  document.getElementById("payBtn").textContent = won(pay) + "원 결제하기";
}
f.querySelectorAll("[name=couponIssueNo]").forEach(r => r.onchange = calc);
document.getElementById("agree").onchange = e => document.getElementById("payBtn").disabled = !e.target.checked;
// 새 배송지를 고르면 입력칸을 비우고, 회원 정보를 고르면 되돌림
f.querySelectorAll("[name=addrMode]").forEach(r => r.onchange = () => f.querySelectorAll(".nf").forEach(i => i.value = r.value === "new" ? "" : i.dataset.def));
calc();
</script>
</body>
</html>
