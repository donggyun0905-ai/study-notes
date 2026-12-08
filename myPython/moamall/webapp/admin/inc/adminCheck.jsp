<%@ page pageEncoding="UTF-8" %>
<%-- 관리자만 들어올 수 있음: 로그인 안 했거나 관리자가 아니면 로그인 화면으로 --%>
<%
    if (idKey == null || !"ADMIN".equals(session.getAttribute("roleKey"))) {
        response.sendRedirect(ctx + "/member/login.jsp?err=" + java.net.URLEncoder.encode("관리자로 로그인해 주세요.", "UTF-8"));
        return;
    }
%>
