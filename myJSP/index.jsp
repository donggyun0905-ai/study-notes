<%@ page contentType="text/html; charset=UTF-8" %>
<html>
<head>
    <title>myapp 환경 확인</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
<h1>myapp 환경 확인 대시보드</h1>

<table>
    <tr><th>항목</th><th>값</th></tr>
    <tr><td>서블릿 컨테이너</td><td><%= application.getServerInfo() %></td></tr>
    <tr><td>서블릿 규격</td><td><%= application.getMajorVersion() %>.<%= application.getMinorVersion() %></td></tr>
    <tr><td>JSP 규격</td><td><%= JspFactory.getDefaultFactory().getEngineInfo().getSpecificationVersion() %></td></tr>
    <tr><td>JVM</td><td><%= System.getProperty("java.version") %> (<%= System.getProperty("java.vendor") %>)</td></tr>
    <tr><td>EL 계산 (1+2)</td><td>${1 + 2}</td></tr>
</table>

<p>
    <a href="hello?name=홍길동">서블릿 매핑 테스트 (한글 파라미터)</a><br>
    <a href="jstl-test.jsp">JSTL 동작 확인</a><br>
    <a href="db-test.jsp">MySQL 연결 확인</a>
</p>
</body>
</html>
