<%@ page pageEncoding="UTF-8" %>
<%-- A03 세그먼트별 고객: 세그먼트 탭 + 고객 목록(구매 요약) · 페이징 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="inc/adminCheck.jsp" %>
<%
    String pageTitle = "세그먼트별 고객", admMenu = "cust";
    final int PER_PAGE = 20;
    AdminSegmentMgr mgr = new AdminSegmentMgr();
    int runId = MUtil.toInt(request.getParameter("run"), mgr.getLatestDoneRunId());
    if (runId == 0) { response.sendRedirect(ctx + "/admin/segmentRun.jsp"); return; }
    int cluster = MUtil.toInt(request.getParameter("cluster"), -1);
    int pageNo = Math.max(1, MUtil.toInt(request.getParameter("page"), 1));
    List<SegmentProfileBean> profiles = mgr.getProfiles(runId);
    int total = mgr.countCustomers(runId, cluster);
    List<Map<String, Object>> rows = mgr.getCustomers(runId, cluster, (pageNo - 1) * PER_PAGE, PER_PAGE);
%>
<%@ include file="inc/adminTop.jsp" %>
<nav class="ptabs" style="margin-top:0">
  <a class="<%= cluster < 0 ? "on" : "" %>" href="?run=<%= runId %>">전체 <%= MUtil.won(mgr.countCustomers(runId, -1)) %></a>
  <% for (SegmentProfileBean p : profiles) { %>
    <a class="<%= cluster == p.getClusterNo() ? "on" : "" %>" href="?run=<%= runId %>&cluster=<%= p.getClusterNo() %>"><%= MUtil.h(p.getSegName()) %> <%= MUtil.won(p.getMemberCnt()) %></a>
  <% } %>
</nav>
<section class="panel">
  <table class="tbl">
    <tr><th>아이디</th><th>이름</th><th>지역</th><th>주문 수</th><th>총 구매액</th><th>마지막 주문</th><th>쿠폰 사용</th></tr>
    <% for (Map<String, Object> r : rows) { %>
    <tr><td><%= MUtil.h((String) r.get("id")) %></td><td><%= MUtil.h((String) r.get("name")) %></td><td><%= MUtil.h((String) r.get("gu")) %></td>
      <td><%= r.get("cnt") %>회</td><td><b><%= MUtil.won((Long) r.get("amt")) %>원</b></td>
      <td><%= MUtil.ymd((LocalDate) r.get("last")) %></td><td><%= r.get("cpn") %>%</td></tr>
    <% } %>
  </table>
  <%= pager("?run=" + runId + "&cluster=" + cluster + "&page=", pageNo, total, PER_PAGE) %>
  <p class="small">총 구매액 순 · 취소 주문 제외 · 실행 #<%= runId %> 기준</p>
</section>
<%@ include file="inc/adminBottom.jsp" %>
</body>
</html>
