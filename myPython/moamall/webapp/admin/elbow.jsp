<%-- k 비교 결과를 AI 서버에서 받아 그대로 전달 (브라우저가 AI 서버에 직접 접속하지 않도록 JSP가 중계) --%>
<%@ page contentType="application/json; charset=UTF-8" pageEncoding="UTF-8" import="moamall.common.*, moamall.segment.*" %>
<%
    if (!"ADMIN".equals(session.getAttribute("roleKey"))) {
        out.print("{\"ok\":false,\"error\":\"관리자만 사용할 수 있어요.\"}");
        return;
    }
    AdminSegmentMgr mgr = new AdminSegmentMgr();
    String body = mgr.elbowJson(2, 8);
    if (body == null) body = "{\"ok\":false,\"error\":\"" + MUtil.js(mgr.getLastError()) + "\"}";
    out.print(body.trim());
%>
