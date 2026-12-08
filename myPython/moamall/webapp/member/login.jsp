<%@ page pageEncoding="UTF-8" %>
<%-- U02 로그인 --%>
<%@ include file="../inc/common.jsp" %>
<%
    String pageTitle = "로그인", menu = "";
    String returnUrl = MUtil.nvl(request.getParameter("returnUrl"), "");
    String err = request.getParameter("err");
    // 아이디 저장 쿠키
    String savedId = "";
    if (request.getCookies() != null)
        for (jakarta.servlet.http.Cookie c : request.getCookies()) if ("saveId".equals(c.getName())) savedId = c.getValue();
%>
<%@ include file="../inc/top.jsp" %>
<main class="auth-bg">
  <form class="box auth" method="post" action="<%= ctx %>/member/loginProc.jsp" data-once>
    <img class="logo" src="<%= ctx %>/images/logo/logo_full.png" alt="모아몰">
    <h1 style="font-size:22px;margin:6px 0 16px">로그인</h1>
    <input type="hidden" name="returnUrl" value="<%= MUtil.h(returnUrl) %>">
    <input class="inp" name="id" value="<%= MUtil.h(savedId) %>" placeholder="아이디" required autofocus>
    <input class="inp" style="margin-top:8px" type="password" name="pw" placeholder="비밀번호" required>
    <div style="text-align:left;font-size:13px;margin:10px 0">
      <label><input type="checkbox" name="saveId" value="Y" <%= savedId.isEmpty() ? "" : "checked" %>> 아이디 저장</label>
      <span style="float:right;color:#7d6f76">아이디 · 비밀번호 찾기</span>
    </div>
    <% if (err != null) { %><div class="msg-err" style="text-align:left;margin-bottom:8px"><%= MUtil.h(err) %></div><% } %>
    <button class="btn p lg block" type="submit">로그인</button>
    <p class="small" style="margin-top:14px">아직 회원이 아니신가요? <a href="<%= ctx %>/member/join.jsp" style="color:var(--b);font-weight:800">회원가입하고 첫 주문 쿠폰 받기</a></p>
    <p class="small" style="margin-top:4px">수업용 테스트 계정: moa1 ~ moa5, biz1, 관리자 admin (비밀번호 1234)</p>
  </form>
</main>
<%@ include file="../inc/bottom.jsp" %>
</body>
</html>
