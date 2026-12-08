<%@ page pageEncoding="UTF-8" %>
<%-- 로그인이 필요한 화면: 로그인하지 않았으면 로그인 화면으로 보내고 원래 주소를 기억 --%>
<%
    if (idKey == null) {
        String back = request.getRequestURI() + (request.getQueryString() == null ? "" : "?" + request.getQueryString());
        if (!"GET".equalsIgnoreCase(request.getMethod())) back = ctx + "/index.jsp";   // POST 처리 화면은 메인으로
        response.sendRedirect(ctx + "/member/login.jsp?returnUrl=" + java.net.URLEncoder.encode(back, "UTF-8"));
        return;
    }
%>
