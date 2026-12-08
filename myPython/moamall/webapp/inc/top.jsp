<%@ page pageEncoding="UTF-8" %>
<%-- 공통 헤더: 이 파일을 포함하기 전에 pageTitle, menu 변수를 선언해야 함 --%>
<%
    int topCartCount = new CartMgr().getCount(idKey);
    SegmentBean topSeg = idKey == null ? null : new SegmentMgr().getMySegment(idKey);
    Map<Integer, String> topCats = new ProductMgr().getCategories();
    String topQ = request.getParameter("q");
%>
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title><%= MUtil.h(pageTitle) %> | 모아몰</title>
<link rel="icon" href="<%= ctx %>/images/logo/logo_emblem.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="<%= ctx %>/css/moamall.css">
</head>
<body data-ctx="<%= ctx %>" data-login="<%= idKey == null ? "N" : "Y" %>">

<div class="topbar"><div class="wrap">
  <span>3만 원 이상 무료배송 · 오후 3시 전 주문 시 내일 도착 (부산 전 지역)</span>
  <span>
  <% if (idKey == null) { %>
    <a href="<%= ctx %>/member/login.jsp">로그인</a> · <a href="<%= ctx %>/member/join.jsp">회원가입</a> · 고객센터
  <% } else { %>
    <%= MUtil.h(nameKey) %>님
    <% if (topSeg != null) { %><span class="seg <%= topSeg.getSegCode() %>" style="font-size:11px;padding:0 7px"><%= topSeg.getLabel() %></span><% } %>
    <% if ("ADMIN".equals(session.getAttribute("roleKey"))) { %> · <a href="<%= ctx %>/admin/index.jsp">관리자</a><% } %>
    · <a href="<%= ctx %>/member/logout.jsp">로그아웃</a> · 고객센터
  <% } %>
  </span>
</div></div>

<div class="hdr"><div class="wrap">
  <a class="brand" href="<%= ctx %>/index.jsp"><img src="<%= ctx %>/images/logo/logo_emblem.png" alt=""><span><b>모아몰</b><small>MOA MALL</small></span></a>
  <form class="search" action="<%= ctx %>/product/productList.jsp">
    <input name="q" value="<%= MUtil.h(topQ) %>" placeholder="생수, 탄산수, 용량으로 검색해 보세요 (예: 2L 12병)">
    <button>검색</button>
  </form>
  <div class="icons">
    <a href="<%= ctx %>/order/cart.jsp"><span class="ic">🛒</span>장바구니<span class="cnt" data-cart-count><%= topCartCount %></span></a>
    <a href="<%= ctx %>/mypage.jsp"><span class="ic">☺</span>마이페이지</a>
  </div>
</div></div>

<div class="gnb"><div class="wrap">
  <a class="all" href="<%= ctx %>/product/productList.jsp">☰ 전체 상품</a>
  <% for (Map.Entry<Integer, String> c : topCats.entrySet()) { %>
    <a class="<%= c.getValue().equals(menu) ? "on" : "" %>" href="<%= ctx %>/product/productList.jsp?cat=<%= c.getKey() %>"><%= c.getValue() %></a>
  <% } %>
  <a class="<%= "정기배송".equals(menu) ? "on" : "sub" %>" href="<%= ctx %>/product/productList.jsp?sub=Y">정기배송</a>
  <span class="sp"></span>
  <a class="<%= "베스트".equals(menu) ? "on" : "" %>" href="<%= ctx %>/product/productList.jsp?sort=popular">베스트</a>
</div></div>
<%  // 처리 화면에서 넘긴 한 번만 보여 줄 안내 (flash)
    String flash = (String) session.getAttribute("flash");
    if (flash != null) { session.removeAttribute("flash"); %>
<div class="wrap"><div class="alert"><%= MUtil.h(flash) %></div></div>
<%  } %>
