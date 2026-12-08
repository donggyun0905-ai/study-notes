<%@ page pageEncoding="UTF-8" %>
<%-- 관리자 첫 화면: 결과가 있으면 대시보드, 없으면 실행 화면 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="inc/adminCheck.jsp" %>
<%
    int latest = new AdminSegmentMgr().getLatestDoneRunId();
    response.sendRedirect(ctx + (latest > 0 ? "/admin/segmentDashboard.jsp" : "/admin/segmentRun.jsp"));
%>
