<%-- 아이디 중복 확인 (AJAX, JSON 응답) --%>
<%@ page contentType="application/json; charset=UTF-8" pageEncoding="UTF-8" import="moamall.member.MemberMgr" %>
<%
    String id = request.getParameter("id");
    boolean exists = id == null || id.isBlank() || new MemberMgr().idExists(id.trim());
%>
{"exists": <%= exists %>}
