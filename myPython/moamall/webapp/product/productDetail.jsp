<%@ page pageEncoding="UTF-8" %>
<%-- U04 상품 상세 : no --%>
<%@ include file="../inc/common.jsp" %>
<%
    ProductMgr mgr = new ProductMgr();
    ProductBean p = mgr.getProduct(MUtil.toInt(request.getParameter("no"), 0));
    if (p == null) { response.sendError(404); return; }

    String pageTitle = p.getName(), menu = p.getCategoryName();
    List<ProductBean> siblings = mgr.getSiblings(p, 3);
    int bestRank = mgr.getBestRank(p.getProductNo());
    ReviewMgr rmgr = new ReviewMgr();
    List<ReviewBean> reviews = rmgr.getList(p.getProductNo(), 0, 10);
    int five = rmgr.getFivePercent(p.getProductNo());
    boolean subscribing = idKey != null && new SubscriptionMgr().isSubscribing(idKey, p.getProductNo());
    LocalDate arrive = MUtil.arrivalDate(LocalDateTime.now());
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap">
  <div class="crumb">홈 › <a href="<%= ctx %>/product/productList.jsp?cat=<%= p.getCategoryId() %>"><%= p.getCategoryName() %></a><%= p.getVolumeMl() > 0 ? " › " + MUtil.volText(p.getVolumeMl()) : "" %></div>
  <div class="detail">
    <!-- 1. 이미지 + 다른 묶음 상품 -->
    <div class="gallery">
      <img class="main" src="<%= ctx %>/images/product/<%= MUtil.h(p.getImage()) %>" alt="<%= MUtil.h(p.getName()) %>">
      <div class="thumbs">
        <a class="on"><img src="<%= ctx %>/images/product/<%= MUtil.h(p.getImage()) %>" alt=""></a>
        <% for (ProductBean s : siblings) { %>
          <a href="<%= ctx %>/product/productDetail.jsp?no=<%= s.getProductNo() %>" title="<%= MUtil.h(s.getName()) %>"><img src="<%= ctx %>/images/product/<%= MUtil.h(s.getImage()) %>" alt=""></a>
        <% } %>
      </div>
    </div>

    <div class="info">
      <!-- 2. 기본 정보 -->
      <% if ("Y".equals(p.getSubscribeYn())) { %><span class="badge b-sub">정기배송</span><% } %>
      <% if (bestRank > 0) { %><span class="badge b-best">BEST <%= bestRank %>위</span><% } %>
      <% if (p.isSoldout()) { %><span class="badge b-out">일시품절</span><% } %>
      <h1 style="font-size:26px;margin:6px 0 0"><%= MUtil.h(p.getName()) %></h1>
      <div class="small"><span class="star"><%= MUtil.stars(p.getAvgRating()) %></span>
        <%= p.getReviewCnt() > 0 ? String.format("%.1f", p.getAvgRating()) + " · 후기 " + p.getReviewCnt() + "개" : "아직 후기가 없어요" %></div>
      <div class="price-big" style="margin-top:12px">
        <% if (p.getRate() > 0) { %><span class="rate"><%= p.getRate() %>%</span><% } %>
        <span class="sale"><%= MUtil.won(p.getSalePrice()) %>원</span>
        <% if (p.getRate() > 0) { %><span class="org"><%= MUtil.won(p.getPrice()) %>원</span><% } %>
      </div>
      <div class="small"><%= p.getVolumeMl() > 0 && !p.isMixed() ? MUtil.volText(p.getVolumeMl()) + " × " + p.getPackQty() + p.getUnitWord() + " · " : "" %><%= p.getUnitText() %></div>

      <!-- 3. 배송 정보 -->
      <div class="dlv">
        <b>배송비</b><%= MUtil.won(MUtil.DELIVERY_FEE) %>원 <span class="small">(<%= MUtil.won(MUtil.FREE_SHIP_MIN) %>원 이상 무료)</span><br>
        <b>도착 예정</b><span style="color:var(--ok);font-weight:700"><%= MUtil.md(arrive) %> 도착</span> <span class="small">오후 3시 전 주문 시 다음 날</span><br>
        <b>재고</b><%= p.isSoldout() ? "<span style='color:var(--sale)'>일시품절</span>" : p.getStock() < 20 ? "남은 수량 " + p.getStock() + "개" : "충분" %>
      </div>

      <% if (p.isSoldout()) { %>
        <button class="btn lg block x" disabled>일시품절 · 재입고 알림 신청 (준비 중)</button>
      <% } else { %>
      <!-- 4. 수량 선택 -->
      <div class="box buybox">
        <span style="flex:1"><%= MUtil.h(p.getName()) %></span>
        <span class="qty" data-max="<%= p.getMaxQty() %>"><button type="button" data-minus>−</button><input id="qty" value="1" inputmode="numeric"><button type="button" data-plus>＋</button></span>
        <b style="font-size:18px" id="lineAmt"><%= MUtil.won(p.getSalePrice()) %>원</b>
      </div>
      <div class="total"><span>총 상품 금액 <span class="small" id="qtyText">(1개)</span></span><b id="totalAmt"><%= MUtil.won(p.getSalePrice()) %>원</b></div>

      <!-- 5. 구매 버튼 : 바로 구매는 이 상품만 주문 화면으로 (POST) -->
      <form method="post" action="<%= ctx %>/order/order.jsp" class="buyfix" style="display:flex;gap:8px" id="buyForm">
        <input type="hidden" name="no" value="<%= p.getProductNo() %>"><input type="hidden" name="qty" id="buyQty" value="1">
        <button type="button" class="btn lg" style="flex:1" id="addBtn">장바구니</button>
        <button class="btn p lg" style="flex:1">바로 구매</button>
      </form>

      <!-- 6. 정기배송 박스 -->
      <% if ("Y".equals(p.getSubscribeYn())) { %>
      <div class="box subbox">
        <% if (subscribing) { %>
          <b style="color:var(--ok)">🔁 이 상품을 정기배송으로 받고 있어요</b>
          <a class="btn sm okb" style="float:right" href="<%= ctx %>/subscribeList.jsp">관리하기</a>
        <% } else { %>
        <b style="color:var(--ok)">🔁 정기배송으로 받으면 매회 5% 더 할인</b>
        <span style="float:right;font-weight:800">회당 <span id="subAmt"><%= MUtil.won(p.getSubscribePrice()) %></span>원</span>
        <div style="margin:10px 0" id="cycles">
          <a class="chip" data-cycle="1">1주마다</a><a class="chip on" data-cycle="2">2주마다</a><a class="chip" data-cycle="4">4주마다</a>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center"><span class="small">언제든 일시정지 · 주기 변경 · 해지 가능</span>
          <a class="btn sm okb" id="subBtn" href="#">정기배송 신청</a></div>
        <% } %>
      </div>
      <% } %>
      <% } %>
    </div>
  </div>

  <!-- 7. 탭 -->
  <nav class="tabs"><a class="on" href="#info">상품 정보</a><a href="#reviews">후기 <%= p.getReviewCnt() %></a><a href="#ship">배송 · 교환 안내</a></nav>
  <div style="display:flex;gap:30px;margin-top:16px;flex-wrap:wrap">
    <section id="info" style="flex:1;min-width:280px;line-height:1.9">
      <b><%= MUtil.h(p.getDescription()) %></b><br>
      <span class="small">카테고리 <%= p.getCategoryName() %> · 정기배송 <%= "Y".equals(p.getSubscribeYn()) ? "가능 (1 · 2 · 4주)" : "불가" %> · 상품 번호 <%= p.getProductNo() %></span>
      <div id="ship" class="box" style="margin-top:16px;font-size:13px"><b>배송 · 교환 안내</b><br>
        부산 전 지역 배송 · 오후 3시 전 주문 시 다음 날 도착 (일요일 제외)<br>
        개봉하지 않은 상품은 받은 날부터 7일 안에 교환 · 반품할 수 있어요. 빈 통은 다음 배송 때 회수합니다.</div>
    </section>
    <section id="reviews" class="box" style="width:440px;max-width:100%">
      <div style="display:flex;gap:16px;align-items:center;padding-bottom:10px;border-bottom:1px solid #f0e6eb">
        <b style="font-size:34px"><%= p.getReviewCnt() > 0 ? String.format("%.1f", p.getAvgRating()) : "-" %></b>
        <div><span class="star"><%= MUtil.stars(p.getAvgRating()) %></span><div class="small">후기 <%= p.getReviewCnt() %>개 · 5점 <%= five %>%</div></div>
      </div>
      <% if (reviews.isEmpty()) { %><p class="small">첫 후기를 남겨 주세요. 구매하고 배송이 완료되면 쓸 수 있어요.</p><% } %>
      <% for (ReviewBean r : reviews) { %>
        <div class="review"><span class="star"><%= MUtil.stars(r.getRating()) %></span> <b><%= MUtil.maskId(r.getMemberId()) %></b>
          <span class="small"><%= MUtil.ymd(r.getRegDate()) %></span><div><%= MUtil.h(r.getContent()) %></div></div>
      <% } %>
    </section>
  </div>
</main>
<%@ include file="../inc/bottom.jsp" %>
<script>
const PRICE = <%= p.getSalePrice() %>, SUB_RATE = 5, NO = <%= p.getProductNo() %>;
const qty = document.getElementById("qty");
let cycle = 2;
function refresh() {
  const n = Number(qty.value) || 1, amt = PRICE * n;
  document.getElementById("lineAmt").textContent = won(amt) + "원";
  document.getElementById("totalAmt").textContent = won(amt) + "원";
  document.getElementById("qtyText").textContent = `(${n}개)`;
  document.getElementById("buyQty").value = n;
  const sub = document.getElementById("subAmt");
  if (sub) sub.textContent = won(amt - Math.floor(amt * SUB_RATE / 100));    // 정기배송 회당 상품 금액
}
qty?.addEventListener("change", refresh);
document.getElementById("addBtn")?.addEventListener("click", () => addCart(NO, Number(qty.value)));
document.querySelectorAll("#cycles [data-cycle]").forEach(c => c.onclick = () => {
  document.querySelectorAll("#cycles .chip").forEach(x => x.classList.remove("on"));
  c.classList.add("on");
  cycle = Number(c.dataset.cycle);
});
document.getElementById("subBtn")?.addEventListener("click", e => {
  e.preventDefault();
  location.href = `${CTX}/subscribe.jsp?no=${NO}&qty=${qty.value}&cycle=${cycle}`;
});
// 탭: 해당 위치로 스크롤
document.querySelectorAll(".tabs a").forEach(a => a.onclick = () => {
  document.querySelectorAll(".tabs a").forEach(x => x.classList.remove("on"));
  a.classList.add("on");
});
</script>
</body>
</html>
