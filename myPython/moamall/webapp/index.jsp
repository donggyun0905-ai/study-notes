<%@ page pageEncoding="UTF-8" %>
<%-- U01 메인 --%>
<%@ include file="inc/common.jsp" %>
<%
    String pageTitle = "물이 필요할 땐 모아몰", menu = "홈";
    ProductMgr pmgr = new ProductMgr();
    List<ProductBean> best = pmgr.getBest(8);                                  // 이번 주 베스트
    List<ProductBean> favs = idKey == null ? new ArrayList<>() : pmgr.getFavorites(idKey, 4);   // 자주 사는 상품
    SegmentBean seg = idKey == null ? null : new SegmentMgr().getMySegment(idKey);
    int couponCnt = idKey == null ? 0 : new CouponMgr().count(idKey, "able");
    SubscriptionBean nextSub = idKey == null ? null : new SubscriptionMgr().getNext(idKey);
%>
<%@ include file="inc/top.jsp" %>

<main class="wrap">
  <div class="main-top">
    <!-- 1. 메인 배너 (4장, 5초마다 전환) -->
    <section class="hero" id="hero">
      <div class="slide on">
        <span class="badge" style="background:#fff;color:var(--b)">정기배송</span>
        <h2>물 떨어질 걱정 없이<br>2주마다 문 앞까지</h2>
        <p>정기배송 신청하면 매회 5% 할인 · 언제든 일시정지</p>
        <a class="btn" style="margin-top:18px;border-color:#fff;color:#fff;background:transparent" href="<%= ctx %>/product/productList.jsp?sub=Y">정기배송 알아보기 →</a>
      </div>
      <div class="slide">
        <span class="badge" style="background:#fff;color:var(--b)">무료배송</span>
        <h2>3만 원 이상이면<br>배송비 0원</h2><p>2L 48병도 무거울 걱정 없이 문 앞까지</p>
        <a class="btn" style="margin-top:18px;border-color:#fff;color:#fff;background:transparent" href="<%= ctx %>/product/productList.jsp?cat=1&sort=unit">병당 가격순 보기 →</a>
      </div>
      <div class="slide">
        <span class="badge" style="background:#fff;color:var(--b)">대용량</span>
        <h2>사무실 · 업소는<br>빈 통 회수까지</h2><p>12L · 15L · 18.9L 통, 다음 배송 때 빈 통 회수</p>
        <a class="btn" style="margin-top:18px;border-color:#fff;color:#fff;background:transparent" href="<%= ctx %>/product/productList.jsp?cat=3">대용량 보기 →</a>
      </div>
      <div class="slide">
        <span class="badge" style="background:#fff;color:var(--b)">햅쌀</span>
        <h2>2026년 햅쌀도<br>생수와 함께</h2><p>쌀 + 생수 세트로 배송비까지 아끼기</p>
        <a class="btn" style="margin-top:18px;border-color:#fff;color:#fff;background:transparent" href="<%= ctx %>/product/productList.jsp?cat=4">쌀·잡곡 보기 →</a>
      </div>
      <img class="art" src="<%= ctx %>/images/logo/logo_emblem.png" alt="">
      <div class="dots"><span class="on"></span><span></span><span></span><span></span></div>
    </section>

    <!-- 2. 내 정보 박스 -->
    <section class="box mybox">
    <% if (idKey == null) { %>
      <div style="font-size:18px;font-weight:800">모아몰에 오신 걸 환영해요</div>
      <p class="small">회원가입하면 <b style="color:var(--b)">첫 주문 3,000원 쿠폰</b>을 바로 드려요.</p>
      <a class="btn p block" href="<%= ctx %>/member/login.jsp">로그인</a>
      <a class="btn block" style="margin-top:8px" href="<%= ctx %>/member/join.jsp">회원가입</a>
    <% } else { %>
      <div class="small">안녕하세요</div>
      <div style="font-size:20px;font-weight:800"><%= MUtil.h(nameKey) %>님
        <% if (seg != null) { %><span class="seg <%= seg.getSegCode() %>"><%= "VIP".equals(seg.getSegCode()) ? "★ " : "" %><%= seg.getLabel() %></span><% } %>
      </div>
      <% if (seg != null && seg.getMessage() != null) { %><div class="small" style="margin-top:4px">"<%= MUtil.h(seg.getMessage()) %>"</div><% } %>
      <div class="stats">
        <div class="stat"><b><%= couponCnt %></b><span>쿠폰</span></div>
        <div class="stat"><b><%= nextSub == null ? "-" : nextSub.getNextDate().getMonthValue() + "/" + String.format("%02d", nextSub.getNextDate().getDayOfMonth()) %></b><span>다음 정기배송</span></div>
      </div>
      <div style="display:flex;gap:8px">
        <a class="btn sm p" style="flex:1" href="<%= ctx %>/couponList.jsp">쿠폰함</a>
        <a class="btn sm" style="flex:1" href="<%= ctx %>/order/orderList.jsp">주문 내역</a>
      </div>
      <% if (nextSub == null) { %><p class="small" style="margin:10px 0 0"><a href="<%= ctx %>/product/productList.jsp?sub=Y" style="color:var(--b)">정기배송으로 5% 아끼기 ›</a></p><% } %>
    <% } %>
    </section>
  </div>

  <!-- 3. 카테고리 바로가기 -->
  <nav class="cats">
    <a href="<%= ctx %>/product/productList.jsp?cat=1"><i>💧</i>생수</a>
    <a href="<%= ctx %>/product/productList.jsp?cat=2"><i>🫧</i>탄산수</a>
    <a href="<%= ctx %>/product/productList.jsp?cat=3"><i>🛢️</i>대용량·업소용</a>
    <a href="<%= ctx %>/product/productList.jsp?cat=4"><i>🌾</i>쌀·잡곡</a>
    <a href="<%= ctx %>/product/productList.jsp?cat=5"><i>🧺</i>용품</a>
    <a href="<%= ctx %>/product/productList.jsp?sub=Y"><i style="background:#F6D3E3">🔁</i>정기배송</a>
  </nav>

  <!-- 4. 자주 사는 상품 (로그인 + 주문 이력이 있을 때만) -->
  <% if (!favs.isEmpty()) { %>
  <div class="sec-t"><%= MUtil.h(nameKey) %>님이 자주 사는 상품<small>최근 6개월 주문 기준</small>
    <a class="more" href="#" id="addAllFav">다시 담기 한 번에 →</a></div>
  <div class="grid4" id="favGrid">
    <% for (ProductBean p : favs) { %><%= card(ctx, p, 0) %><% } %>
  </div>
  <% } %>

  <!-- 5. 이번 주 베스트 -->
  <div class="sec-t">이번 주 베스트<small>최근 30일 판매량</small><a class="more" href="<%= ctx %>/product/productList.jsp?sort=popular">전체 보기 →</a></div>
  <div class="grid4">
    <% for (int i = 0; i < best.size(); i++) { %><%= card(ctx, best.get(i), i + 1) %><% } %>
  </div>

  <!-- 6. 서비스 안내 -->
  <div class="svc">
    <div><b>3만 원 이상 무료배송</b><div class="small">3만 원 미만은 배송비 3,000원</div></div>
    <div><b>빈 통 회수</b><div class="small">12L·15L·18.9L 통은 다음 배송 때 회수</div></div>
    <div><b>오후 3시 전 주문</b><div class="small">부산 전 지역 내일 도착</div></div>
  </div>
</main>

<%@ include file="inc/bottom.jsp" %>
<script>
// 배너 자동 전환 (5초) + 점 클릭 이동
(() => {
  const slides = document.querySelectorAll("#hero .slide"), dots = document.querySelectorAll("#hero .dots span");
  let cur = 0;
  const show = i => { slides[cur].classList.remove("on"); dots[cur].classList.remove("on"); cur = i; slides[cur].classList.add("on"); dots[cur].classList.add("on"); };
  dots.forEach((d, i) => d.onclick = () => show(i));
  setInterval(() => show((cur + 1) % slides.length), 5000);
})();
// 자주 사는 상품 한 번에 담기
document.getElementById("addAllFav")?.addEventListener("click", async e => {
  e.preventDefault();
  for (const b of document.querySelectorAll("#favGrid [data-add-cart]")) await addCart(b.dataset.addCart, 1);
});
</script>
</body>
</html>
