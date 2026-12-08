<%@ page pageEncoding="UTF-8" %>
<%-- 로그인 처리 (화면 없음) --%>
<%@ include file="../inc/common.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/member/login.jsp"); return; }
    String id = MUtil.nvl(request.getParameter("id"), "").trim();
    String pw = MUtil.nvl(request.getParameter("pw"), "");
    String returnUrl = request.getParameter("returnUrl");
    String back = ctx + "/member/login.jsp?returnUrl=" + java.net.URLEncoder.encode(MUtil.nvl(returnUrl, ""), "UTF-8") + "&err=";

    MemberMgr mgr = new MemberMgr();
    int locked = mgr.lockedMinutes(id);
    if (locked > 0) {
        response.sendRedirect(back + java.net.URLEncoder.encode("로그인을 5번 틀려 " + locked + "분 뒤에 다시 시도할 수 있어요.", "UTF-8"));
        return;
    }
    MemberBean m = mgr.login(id, pw);
    if (m == null) {
        response.sendRedirect(back + java.net.URLEncoder.encode("아이디 또는 비밀번호가 맞지 않습니다. (5회 틀리면 10분간 로그인 제한)", "UTF-8"));
        return;
    }
    if (!"ACTIVE".equals(m.getStatus())) {
        response.sendRedirect(back + java.net.URLEncoder.encode("탈퇴했거나 사용할 수 없는 계정이에요.", "UTF-8"));
        return;
    }

    session.invalidate();                       // 로그인 전 세션을 버리고 새로 발급 (세션 고정 공격 방지)
    session = request.getSession(true);
    session.setAttribute("idKey", m.getMemberId());
    session.setAttribute("nameKey", m.getName());
    session.setAttribute("roleKey", m.getRole());

    // 아이디 저장 (30일)
    jakarta.servlet.http.Cookie ck = new jakarta.servlet.http.Cookie("saveId", "Y".equals(request.getParameter("saveId")) ? id : "");
    ck.setMaxAge("Y".equals(request.getParameter("saveId")) ? 60 * 60 * 24 * 30 : 0);
    ck.setPath(ctx);
    ck.setHttpOnly(true);
    response.addCookie(ck);

    if ("ADMIN".equals(m.getRole())) { response.sendRedirect(ctx + "/admin/index.jsp"); return; }   // 관리자는 관리자 화면으로
    response.sendRedirect(safeReturn(request, returnUrl, ctx + "/index.jsp"));
%>
