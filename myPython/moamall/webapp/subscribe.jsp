<%@ page pageEncoding="UTF-8" %>
<%-- U08 정기배송 신청 : no · qty · cycle --%>
<%@ include file="inc/common.jsp" %>
<%@ include file="inc/loginCheck.jsp" %>
<%
    String pageTitle = "정기배송 신청", menu = "정기배송";
    ProductBean p = new ProductMgr().getProduct(MUtil.toInt(request.getParameter("no"), 0));
    if (p == null || !p.isSubscribable()) { response.sendRedirect(ctx + "/product/productList.jsp?sub=Y"); return; }
    if (new SubscriptionMgr().isSubscribing(idKey, p.getProductNo())) { response.sendRedirect(ctx + "/subscribeList.jsp"); return; }
    int qty = Math.max(1, Math.min(20, MUtil.toInt(request.getParameter("qty"), 1)));
    int cycle = MUtil.toInt(request.getParameter("cycle"), 2);
    if (cycle != 1 && cycle != 4) cycle = 2;
    // 첫 배송일 기본값: 내일 (일요일이면 모레)
    LocalDate first = LocalDate.now().plusDays(1);
    if (first.getDayOfWeek() == DayOfWeek.SUNDAY) first = first.plusDays(1);
    String err = request.getParameter("err");
%>
<%@ include file="inc/top.jsp" %>
<main class="wrap">
  <h1 class="page-t">정기배송 신청</h1>
  <% if (err != null) { %><div class="alert err"><%= MUtil.h(err) %></div><% } %>
  <form method="post" action="<%= ctx %>/subscribeProc.jsp" id="subForm" data-once>
  <input type="hidden" name="no" value="<%= p.getProductNo() %>">
  <div class="two">
    <div class="left">
      <!-- 1. 상품 · 수량 -->
      <div class="box" style="display:flex;gap:16px;align-items:center">
        <img src="<%= ctx %>/images/product/<%= MUtil.h(p.getImage()) %>" style="width:90px;border-radius:8px" alt="">
        <div style="flex:1"><b style="font-size:17px"><%= MUtil.h(p.getName()) %></b>
          <div class="small"><%= MUtil.won(p.getSalePrice()) %>원 → 정기배송 5% 할인 <%= MUtil.won(p.getSubscribePrice()) %>원</div></div>
        <span class="qty" data-max="20"><button type="button" data-minus>−</button><input name="qty" id="qty" value="<%= qty %>"><button type="button" data-plus>＋</button></span>
      </div>

      <!-- 2. 배송 주기 -->
      <span class="lbl" style="font-size:15px;margin-top:18px">배송 주기</span>
      <div class="pays">
        <% int[] cycles = {1, 2, 4}; String[] notes = {"한 달 약 4회", "가장 많이 선택해요", "한 달 1회"};
           for (int i = 0; i < 3; i++) { %>
        <label class="opt" style="flex-direction:column"><input type="radio" name="cycle" value="<%= cycles[i] %>" <%= cycles[i] == cycle ? "checked" : "" %> style="display:none">
          <b style="font-size:18px"><%= cycles[i] %>주마다</b><span class="small"><%= notes[i] %></span></label>
        <% } %>
      </div>

      <div style="display:flex;gap:18px;margin-top:18px;flex-wrap:wrap">
        <!-- 3. 첫 배송일 -->
        <div class="box" style="width:300px"><b>첫 배송일</b>
          <input class="inp" type="date" name="startDate" id="startDate" style="margin-top:8px" value="<%= first %>"
                 min="<%= LocalDate.now().plusDays(1) %>" max="<%= LocalDate.now().plusDays(30) %>" required>
          <div class="small" style="margin-top:6px">내일부터 30일 안, 일요일은 고를 수 없어요</div>
          <div class="msg-err" id="dateErr"></div>
        </div>
        <!-- 4. 일정 미리 보기 -->
        <div class="box" style="flex:1"><b>배송 일정 미리 보기</b>
          <ol id="schedule" style="line-height:2.1;margin:6px 0 0;padding-left:20px"></ol>
          <div class="small">1회차는 신청과 함께 주문되고, 2회차부터 주기마다 자동 주문돼요.</div>
        </div>
      </div>
    </div>

    <!-- 5. 회당 금액 -->
    <div class="right"><div class="box sum">
      <b style="font-size:16px">회당 결제 금액</b>
      <div class="row" style="margin-top:8px"><span>상품 금액 (<span id="q2"></span>개)</span><b id="goods"></b></div>
      <div class="row"><span>정기배송 할인 5%</span><b style="color:var(--sale)" id="disc"></b></div>
      <div class="row"><span>배송비</span><b id="fee"></b></div>
      <div class="row tot"><span>회당</span><b id="pay"></b></div>
      <div class="small" id="tip" style="margin:8px 0"></div>
      <label style="display:block;font-size:12.5px;margin:10px 0"><input type="checkbox" id="agree"> 매 회차 배송 2일 전 등록 카드로 자동 결제되는 것에 동의합니다.</label>
      <button class="btn d lg block" type="submit" id="subBtn" disabled>정기배송 시작하기</button>
    </div></div>
  </div>
  </form>
</main>
<%@ include file="inc/bottom.jsp" %>
<script>
const PRICE = <%= p.getSalePrice() %>, RATE = 5, FREE = <%= MUtil.FREE_SHIP_MIN %>, FEE = <%= MUtil.DELIVERY_FEE %>;
const f = document.getElementById("subForm"), days = ["일","월","화","수","목","금","토"];
function calc() {
  const q = Number(f.qty.value) || 1, cycle = Number(f.cycle.value);
  const goods = PRICE * q, disc = Math.floor(goods * RATE / 100), fee = goods >= FREE ? 0 : FEE;
  document.getElementById("q2").textContent = q;
  document.getElementById("goods").textContent = won(goods) + "원";
  document.getElementById("disc").textContent = "−" + won(disc) + "원";
  document.getElementById("fee").textContent = won(fee) + "원";
  document.getElementById("pay").textContent = won(goods - disc + fee) + "원";
  const need = Math.ceil(FREE / PRICE) - q;
  document.getElementById("tip").textContent = fee ? `3만 원 이상이면 배송비 무료 — 수량을 ${need}개 더 늘려 보세요.` : "배송비 무료가 적용됐어요.";
  // 일정 미리 보기 (4회차) + 일요일 검사
  const d = new Date(f.startDate.value + "T00:00:00");
  const err = document.getElementById("dateErr");
  err.textContent = isNaN(d) ? "날짜를 골라 주세요." : d.getDay() === 0 ? "일요일은 배송하지 않아요. 다른 날을 골라 주세요." : "";
  document.getElementById("schedule").innerHTML = isNaN(d) ? "" : [0, 1, 2, 3].map(i => {
    const x = new Date(d); x.setDate(x.getDate() + i * 7 * cycle);
    return `<li>${i ? "" : "<b style='color:var(--b)'>"}${x.getMonth() + 1}월 ${x.getDate()}일(${days[x.getDay()]})${i ? "" : "</b>"}</li>`;
  }).join("");
  document.getElementById("subBtn").disabled = !document.getElementById("agree").checked || !!err.textContent;
}
f.addEventListener("change", calc);
f.querySelectorAll("[name=cycle]").forEach(r => r.closest(".opt").onclick = () => { r.checked = true; calc(); });
calc();
</script>
</body>
</html>
