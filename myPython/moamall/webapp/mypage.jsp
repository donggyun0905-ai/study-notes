<%@ page pageEncoding="UTF-8" %>
<%-- U09 마이페이지 --%>
<%@ include file="inc/common.jsp" %>
<%@ include file="inc/loginCheck.jsp" %>
<%
    String pageTitle = "마이페이지", menu = "마이", mySide = "home";
    SegmentBean seg = new SegmentMgr().getMySegment(idKey);
    OrderMgr omgr = new OrderMgr();
    SubscriptionMgr smgr = new SubscriptionMgr();
    int couponCnt = new CouponMgr().count(idKey, "able");
    int subCnt = smgr.count(idKey, "ACTIVE");
    int shipCnt = omgr.countByStatus(idKey, "SHIPPING");
    int reviewCnt = new ReviewMgr().countWritable(idKey);
    List<OrderBean> recent = omgr.getRecent(idKey, 3);
    SubscriptionBean next = smgr.getNext(idKey);
%>
<%@ include file="inc/top.jsp" %>
<main class="wrap mylayout">
  <%@ include file="inc/mySide.jsp" %>
  <div class="body">
    <!-- 1. 세그먼트 카드 -->
    <section class="segcard">
      <img src="<%= ctx %>/images/logo/logo_emblem.png" alt="">
      <div style="flex:1">
      <% if (seg != null) { %>
        <div style="font-size:22px;font-weight:800"><%= MUtil.h(nameKey) %>님은
          <span class="seg <%= seg.getSegCode() %>" style="font-size:15px"><%= "VIP".equals(seg.getSegCode()) ? "★ " : "" %><%= seg.getLabel() %></span> 고객이에요</div>
        <div style="color:#5a4d53;margin-top:4px">"<%= MUtil.h(seg.getMessage()) %>"</div>
        <div class="small" style="margin-top:4px">등급은 최근 구매 기록으로 정기적으로 다시 정해져요 · 기준일 <%= MUtil.ymd(seg.getRunAt()) %></div>
      <% } else { %>
        <div style="font-size:22px;font-weight:800"><%= MUtil.h(nameKey) %>님, 반가워요</div>
        <div style="color:#5a4d53;margin-top:4px">첫 구매 후 <%= MUtil.h(nameKey) %>님께 맞는 혜택을 알려 드려요.</div>
      <% } %>
      </div>
    </section>

    <!-- 2. 요약 숫자 -->
    <section class="box stats" style="padding:6px">
      <a class="stat" href="<%= ctx %>/couponList.jsp"><b><%= couponCnt %>장</b><span>사용 가능 쿠폰</span></a>
      <a class="stat" href="<%= ctx %>/subscribeList.jsp"><b><%= subCnt %>건</b><span>정기배송 이용 중</span></a>
      <a class="stat" href="<%= ctx %>/order/orderList.jsp"><b><%= shipCnt %>건</b><span>배송 중</span></a>
      <a class="stat" href="<%= ctx %>/order/orderList.jsp"><b><%= reviewCnt %>개</b><span>작성 가능한 후기</span></a>
    </section>

    <div class="two" style="margin-top:4px">
      <!-- 3. 최근 주문 -->
      <section class="box left"><b style="font-size:16px">최근 주문</b><a class="small" style="float:right" href="<%= ctx %>/order/orderList.jsp">전체 보기 ›</a>
        <% if (recent.isEmpty()) { %><p class="small">아직 주문이 없어요.</p><% } else { %>
        <table class="tbl" style="margin-top:8px;font-size:13px">
          <tr><th>주문일</th><th>상품</th><th>금액</th><th>상태</th></tr>
          <% for (OrderBean o : recent) { %>
          <tr><td><%= o.getOrderDate().getMonthValue() %>.<%= String.format("%02d", o.getOrderDate().getDayOfMonth()) %></td>
            <td class="l"><a href="<%= ctx %>/order/orderDetail.jsp?no=<%= o.getOrderNo() %>"><%= MUtil.h(o.getTitle()) %><%= o.isSubscribe() ? " (정기)" : "" %></a></td>
            <td><%= MUtil.won(o.getPayAmount()) %>원</td>
            <td><span class="badge <%= "PAID".equals(o.getStatus()) ? "b-paid" : "CANCEL".equals(o.getStatus()) ? "b-cancel" : "b-sub" %>"><%= MUtil.orderStatus(o.getStatus()) %></span></td></tr>
          <% } %>
        </table>
        <% } %>
      </section>

      <!-- 4. 정기배송 -->
      <section class="box right" style="position:static"><b style="font-size:16px">정기배송</b>
        <% if (next == null) { %>
          <p class="small">정기배송으로 매회 5% 아껴 보세요.</p><a class="btn sm p" href="<%= ctx %>/product/productList.jsp?sub=Y">정기배송 상품 보기</a>
        <% } else { %>
          <div style="display:flex;gap:10px;margin-top:10px;align-items:center">
            <img src="<%= ctx %>/images/product/<%= MUtil.h(next.getImage()) %>" style="width:64px;border-radius:8px" alt="">
            <div><b><%= MUtil.h(next.getProductName()) %> × <%= next.getQty() %></b>
              <div class="small"><%= next.getCycleWeeks() %>주마다 · 회당 <%= MUtil.won(next.getPayPerDelivery()) %>원</div>
              <div style="color:var(--ok);font-weight:700;font-size:13.5px">다음 배송 <%= MUtil.md(next.getNextDate()) %></div></div>
          </div>
          <a class="btn sm block" style="margin-top:10px" href="<%= ctx %>/subscribeList.jsp">관리하기</a>
        <% } %>
      </section>
    </div>
  </div>
</main>
<%@ include file="inc/bottom.jsp" %>
</body>
</html>
