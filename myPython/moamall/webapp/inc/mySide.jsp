<%@ page pageEncoding="UTF-8" %>
<%-- 마이페이지 왼쪽 메뉴: 포함하기 전에 mySide 변수(현재 메뉴)를 선언 --%>
<aside class="side">
  <div class="h">마이페이지</div>
  <a class="<%= "home".equals(mySide) ? "on" : "" %>" href="<%= ctx %>/mypage.jsp">홈</a>
  <a class="<%= "order".equals(mySide) ? "on" : "" %>" href="<%= ctx %>/order/orderList.jsp">주문 내역</a>
  <a class="<%= "sub".equals(mySide) ? "on" : "" %>" href="<%= ctx %>/subscribeList.jsp">정기배송 관리</a>
  <a class="<%= "coupon".equals(mySide) ? "on" : "" %>" href="<%= ctx %>/couponList.jsp">쿠폰함</a>
  <a href="<%= ctx %>/member/logout.jsp">로그아웃</a>
</aside>
