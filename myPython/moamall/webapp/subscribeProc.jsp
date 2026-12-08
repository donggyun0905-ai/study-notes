<%@ page pageEncoding="UTF-8" %>
<%-- 정기배송 처리 : mode 없음 = 신청 / change · skip · pause · resume · cancel = 관리 --%>
<%@ include file="inc/common.jsp" %>
<%@ include file="inc/loginCheck.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/subscribeList.jsp"); return; }
    SubscriptionMgr mgr = new SubscriptionMgr();
    String mode = request.getParameter("mode");

    if (mode == null) {   // 신청
        int no = MUtil.toInt(request.getParameter("no"), 0);
        int qty = MUtil.toInt(request.getParameter("qty"), 1);
        int cycle = MUtil.toInt(request.getParameter("cycle"), 2);
        LocalDate start = null;
        try { start = LocalDate.parse(request.getParameter("startDate")); } catch (Exception ignore) { }
        try {
            int orderNo = mgr.create(new MemberMgr().getMember(idKey), no, qty, cycle, start);
            session.setAttribute("flash", "정기배송을 시작했어요. 1회차 주문이 접수되었습니다.");
            response.sendRedirect(ctx + "/order/orderDone.jsp?no=" + orderNo);
        } catch (OrderException e) {
            response.sendRedirect(ctx + "/subscribe.jsp?no=" + no + "&qty=" + qty + "&cycle=" + cycle
                    + "&err=" + java.net.URLEncoder.encode(e.getMessage(), "UTF-8"));
        }
        return;
    }

    // 관리 (이용 중 · 일시정지 · 해지)
    String msg = mgr.change(idKey, MUtil.toInt(request.getParameter("subNo"), 0), mode,
            MUtil.toInt(request.getParameter("cycle"), 0), MUtil.toInt(request.getParameter("qty"), 0), request.getParameter("reason"));
    String done = "change".equals(mode) ? "주기 · 수량을 바꿨어요."
            : "skip".equals(mode) ? "이번 회차를 건너뛰었어요."
            : "pause".equals(mode) ? "정기배송을 일시정지했어요."
            : "resume".equals(mode) ? "정기배송을 다시 시작했어요." : "정기배송을 해지했어요.";
    session.setAttribute("flash", msg == null ? done : msg);
    response.sendRedirect(ctx + "/subscribeList.jsp?status=" + ("resume".equals(mode) && msg == null ? "ACTIVE" : MUtil.nvl(request.getParameter("tab"), "ACTIVE")));
%>
