<%@ page contentType="text/html; charset=UTF-8" %>
<%@ page import="java.sql.*" %>
<%@ page import="com.example.myapp.db.DB" %>
<html>
<head>
    <title>MySQL 연결 확인</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
<h1>MySQL 연결 확인</h1>

<%
    try (Connection conn = DB.getConnection();
         Statement stmt = conn.createStatement();
         ResultSet rs = stmt.executeQuery("SELECT id, name FROM members")) {
%>
<p class="ok">연결 성공</p>
<table>
    <tr><th>id</th><th>name</th></tr>
    <%
        while (rs.next()) {
    %>
    <tr><td><%= rs.getInt("id") %></td><td><%= rs.getString("name") %></td></tr>
    <%
        }
    %>
</table>
<%
    } catch (Exception e) {
%>
<p class="fail">연결 실패: <%= e.getMessage() %></p>
<p>src/main/resources/db.properties 의 db.password 를 실제 비밀번호로 바꾸고 mvn clean package 로 다시 빌드했는지 확인하세요.</p>
<%
    }
%>

<p><a href="index.jsp">← 돌아가기</a></p>
</body>
</html>
