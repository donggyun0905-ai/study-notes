<%@ page pageEncoding="UTF-8" %>
<%-- 공통 푸터 + 모바일 하단 탭 + 공통 스크립트 --%>
<div class="ftr"><div class="wrap">
  <div><b>모아몰 (MoaMall)</b> · 수업용 가상 쇼핑몰<br>부산광역시 해운대구 모아로 1 · 사업자등록번호 000-00-00000<br>상품 정보 출처: 스파클몰 공개 정보 (교육용 예제)</div>
  <div><b>고객센터 051-000-0000</b><br>평일 09:00~18:00 (점심 12~13시)<br>help@example.com</div>
  <div><b>이용안내</b><br>이용약관 · 개인정보처리방침<br>배송 · 교환 · 반품 안내</div>
</div></div>

<nav class="mtab">
  <a class="<%= "홈".equals(menu) ? "on" : "" %>" href="<%= ctx %>/index.jsp">⌂<br>홈</a>
  <a href="<%= ctx %>/product/productList.jsp">☰<br>상품</a>
  <a class="<%= "정기배송".equals(menu) ? "on" : "" %>" href="<%= ctx %>/product/productList.jsp?sub=Y">🔁<br>정기배송</a>
  <a href="<%= ctx %>/order/cart.jsp">🛒<br>장바구니</a>
  <a class="<%= "마이".equals(menu) ? "on" : "" %>" href="<%= ctx %>/mypage.jsp">☺<br>마이</a>
</nav>

<div id="toast"></div>
<script src="<%= ctx %>/js/moamall.js"></script>
