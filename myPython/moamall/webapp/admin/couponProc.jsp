<%@ page pageEncoding="UTF-8" %>
<%-- 세그먼트 쿠폰 일괄 발급 (가장 최근 실행만) --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="inc/adminCheck.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/admin/segmentDashboard.jsp"); return; }
    AdminSegmentMgr mgr = new AdminSegmentMgr();
    int runId = MUtil.toInt(request.getParameter("run"), 0);
    String seg = MUtil.nvl(request.getParameter("seg"), "");
    if (runId != mgr.getLatestDoneRunId()) {
        session.setAttribute("flash", "가장 최근 실행 결과로만 쿠폰을 발급할 수 있어요.");
    } else if (!seg.matches("VIP|NORMAL|BARGAIN|NEW|CHURN")) {
        session.setAttribute("flash", "잘못된 세그먼트예요.");
    } else {
        int n = mgr.issueCoupons(runId, seg);
        session.setAttribute("flash", MUtil.segLabel(seg) + " 세그먼트에 쿠폰 " + MUtil.won(n) + "장을 발급했어요.");
    }
    response.sendRedirect(ctx + "/admin/segmentDashboard.jsp?run=" + runId);
%>
