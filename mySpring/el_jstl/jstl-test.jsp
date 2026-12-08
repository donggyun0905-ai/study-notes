<%@ page contentType="text/html; charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<fmt:setLocale value="ko_KR" />
<html>
<head>
    <title>JSTL 동작 확인</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
<h1>JSTL 3.0 동작 확인</h1>

<c:set var="num" value="12345.678" />
<p>숫자 포맷: <fmt:formatNumber value="${num}" pattern="#,##0.00" /></p>

<c:set var="today" value="<%= new java.util.Date() %>" />
<p>오늘 날짜: <fmt:formatDate value="${today}" pattern="yyyy-MM-dd" /></p>

<ul>
    <c:forEach var="i" begin="1" end="5">
        <li>반복 ${i}</li>
    </c:forEach>
</ul>

<p><a href="index.jsp">← 돌아가기</a></p>
</body>
</html>
