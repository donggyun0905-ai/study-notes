<%@ page pageEncoding="UTF-8" %>
<%-- 세그먼트 계산 요청: POST k → AI 서버 /segment/run → 성공하면 대시보드로 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="inc/adminCheck.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/admin/segmentRun.jsp"); return; }
    int k = MUtil.toInt(request.getParameter("k"), 5);
    if (k < 2 || k > 8) k = 5;
    AdminSegmentMgr mgr = new AdminSegmentMgr();
    int runId = mgr.runSegment(k);
    if (runId > 0) {
        session.setAttribute("flash", "세그먼트 계산이 끝났어요 (실행 #" + runId + ", k=" + k + "). 세그먼트별 쿠폰을 발급할 수 있어요.");
        response.sendRedirect(ctx + "/admin/segmentDashboard.jsp?run=" + runId);
    } else {
        response.sendRedirect(ctx + "/admin/segmentRun.jsp?err=" + java.net.URLEncoder.encode(mgr.getLastError(), "UTF-8"));
    }
%>
