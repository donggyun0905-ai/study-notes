<%@ page pageEncoding="UTF-8" %>
<%-- 로그아웃 --%>
<%@ include file="../inc/common.jsp" %>
<%
    session.invalidate();
    response.sendRedirect(ctx + "/index.jsp");
%>
