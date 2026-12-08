<%@ page pageEncoding="UTF-8" %>
<%-- 관리자 공통 머리: 포함 전에 pageTitle, admMenu 선언 --%>
<%
    boolean aiAlive = AIClient.isAlive();
    String admFlash = (String) session.getAttribute("flash");
    if (admFlash != null) session.removeAttribute("flash");
%>
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title><%= MUtil.h(pageTitle) %> | 모아몰 관리자</title>
<link rel="icon" href="<%= ctx %>/images/logo/logo_emblem.png">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="<%= ctx %>/css/moamall.css">
</head>
<body data-ctx="<%= ctx %>" data-login="Y">
<div class="adm">
  <aside class="adm-side">
    <a class="brand" href="<%= ctx %>/admin/index.jsp"><img src="<%= ctx %>/images/logo/logo_emblem.png" alt="" style="height:38px"><span><b>모아몰</b><small>ADMIN</small></span></a>
    <nav>
      <div class="h">고객 세그먼트</div>
      <a class="<%= "run".equals(admMenu) ? "on" : "" %>" href="<%= ctx %>/admin/segmentRun.jsp">세그먼트 실행</a>
      <a class="<%= "dash".equals(admMenu) ? "on" : "" %>" href="<%= ctx %>/admin/segmentDashboard.jsp">세그먼트 대시보드</a>
      <a class="<%= "cust".equals(admMenu) ? "on" : "" %>" href="<%= ctx %>/admin/segmentCustomers.jsp">세그먼트별 고객</a>
      <div class="h">쇼핑몰</div>
      <a href="<%= ctx %>/index.jsp" target="_blank">사용자 화면 열기 ↗</a>
      <a href="<%= ctx %>/member/logout.jsp">로그아웃</a>
    </nav>
  </aside>
  <main class="adm-main">
    <div class="adm-head"><h1><%= MUtil.h(pageTitle) %></h1>
      <span class="ai-state <%= aiAlive ? "on" : "off" %>">AI 서버 <%= aiAlive ? "연결됨" : "꺼져 있음" %> · <%= AIClient.AI_URL %></span></div>
    <% if (admFlash != null) { %><div class="alert"><%= MUtil.h(admFlash) %></div><% } %>
