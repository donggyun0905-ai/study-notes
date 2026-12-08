<%@ page pageEncoding="UTF-8" %>
<%-- A02 세그먼트 대시보드: 실행 정보 · 세그먼트 카드(평균 특성 · 쿠폰 발급) · PCA 산점도 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="inc/adminCheck.jsp" %>
<%
    String pageTitle = "세그먼트 대시보드", admMenu = "dash";
    AdminSegmentMgr mgr = new AdminSegmentMgr();
    int runId = MUtil.toInt(request.getParameter("run"), mgr.getLatestDoneRunId());
    SegmentRunBean run = runId > 0 ? mgr.getRun(runId) : null;
    if (run == null || !"DONE".equals(run.getStatus())) { response.sendRedirect(ctx + "/admin/segmentRun.jsp"); return; }
    List<SegmentProfileBean> profiles = mgr.getProfiles(runId);
    boolean latest = runId == mgr.getLatestDoneRunId();
%>
<%@ include file="inc/adminTop.jsp" %>

<!-- 1. 실행 정보 -->
<div class="kpis">
  <div class="kpi"><span>실행</span><b>#<%= run.getRunId() %> <span class="small"><%= latest ? "사용자 화면에 적용 중" : "이전 결과" %></span></b></div>
  <div class="kpi"><span>대상 회원 · k</span><b><%= MUtil.won(run.getMemberCnt()) %>명 · <%= run.getK() %>개</b></div>
  <div class="kpi"><span>실루엣 점수 (−1~1)</span><b><%= String.format("%.3f", run.getSilhouette()) %></b></div>
  <div class="kpi"><span>PCA 2축 설명력</span><b><%= Math.round(run.getExplainedRatio() * 100) %>%</b></div>
</div>

<!-- 2. 세그먼트 카드 -->
<div class="segs">
<% for (SegmentProfileBean p : profiles) { %>
  <section class="segc" data-seg="<%= p.getSegCode() %>">
    <div class="top"><b><%= MUtil.h(p.getSegName()) %> <span class="small"><%= p.getSegCode() %> · 군집 <%= p.getClusterNo() %></span></b><span class="cnt"><%= MUtil.won(p.getMemberCnt()) %>명</span></div>
    <div class="small">고객 화면 표시: <span class="seg <%= p.getSegCode() %>" style="font-size:11px"><%= p.getCustomerLabel() %></span></div>
    <dl>
      <dt>마지막 구매 후</dt><dd><%= Math.round(p.getAvgRecency()) %>일</dd>
      <dt>구매 횟수</dt><dd><%= String.format("%.1f", p.getAvgFrequency()) %>회</dd>
      <dt>총 구매액</dt><dd><%= MUtil.won(Math.round(p.getAvgMonetary())) %>원</dd>
      <dt>평균 주문액</dt><dd><%= MUtil.won(Math.round(p.getAvgAmount())) %>원</dd>
      <dt>쿠폰 사용 비율</dt><dd><%= Math.round(p.getAvgCoupon() * 100) %>%</dd>
      <dt>가입 후</dt><dd><%= Math.round(p.getAvgTenure()) %>일</dd>
    </dl>
    <p class="small" style="min-height:36px">"<%= MUtil.h(p.getMessage()) %>"</p>
    <% if (p.getCouponName() == null) { %><span class="small">연결된 쿠폰 없음</span>
    <% } else if (p.getIssuedCnt() > 0) { %><span class="btn sm g x">'<%= MUtil.h(p.getCouponName()) %>' <%= MUtil.won(p.getIssuedCnt()) %>장 발급됨</span>
    <% } else { %>
      <form method="post" action="<%= ctx %>/admin/couponProc.jsp" class="issueForm">
        <input type="hidden" name="run" value="<%= runId %>"><input type="hidden" name="seg" value="<%= p.getSegCode() %>">
        <button class="btn sm p block" <%= latest ? "" : "disabled" %>>'<%= MUtil.h(p.getCouponName()) %>' 발급</button></form>
    <% } %>
    <a class="small" style="display:block;margin-top:6px" href="<%= ctx %>/admin/segmentCustomers.jsp?run=<%= runId %>&cluster=<%= p.getClusterNo() %>">고객 목록 ›</a>
  </section>
<% } %>
</div>

<!-- 3. PCA 산점도 -->
<section class="panel">
  <h2>고객 분포 (PCA 2차원) <span class="small">특성 6개를 2개 축으로 줄여 그림 · 점 하나가 회원 한 명 · 이 그림은 전체 정보의 <%= Math.round(run.getExplainedRatio() * 100) %>%를 보여 줌</span></h2>
  <canvas id="scatter" width="1000" height="440" style="width:100%;background:#fcf8fa;border-radius:8px"></canvas>
  <div class="legend" id="legend"></div>
</section>
<%@ include file="inc/adminBottom.jsp" %>
<script>
const PTS = <%= mgr.getPointsJson(runId) %>;   // [[pc1, pc2, 군집], …]
const CLUSTER = { <% for (SegmentProfileBean p : profiles) { %><%= p.getClusterNo() %>: ["<%= p.getSegCode() %>", "<%= MUtil.js(p.getSegName()) %>", <%= p.getMemberCnt() %>], <% } %> };
document.querySelectorAll(".segc").forEach(c => c.style.setProperty("--sc", SEG_COLOR[c.dataset.seg]));
// 산점도: 좌표 범위를 캔버스 크기에 맞춰 점 찍기
(() => {
  const cv = document.getElementById("scatter"), g = cv.getContext("2d"), W = cv.width, H = cv.height, pad = 30;
  const xs = PTS.map(p => p[0]), ys = PTS.map(p => p[1]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const sx = x => pad + (x - x0) / (x1 - x0) * (W - 2 * pad), sy = y => H - pad - (y - y0) / (y1 - y0) * (H - 2 * pad);
  g.strokeStyle = "#e6dce1"; g.beginPath(); g.moveTo(sx(0), pad); g.lineTo(sx(0), H - pad); g.moveTo(pad, sy(0)); g.lineTo(W - pad, sy(0)); g.stroke();
  g.globalAlpha = .6;
  PTS.forEach(([x, y, c]) => { g.fillStyle = SEG_COLOR[CLUSTER[c][0]]; g.beginPath(); g.arc(sx(x), sy(y), 3.2, 0, 7); g.fill(); });
  g.globalAlpha = 1; g.fillStyle = "#7d6f76"; g.font = "13px sans-serif"; g.fillText("PC1 →", W - 70, sy(0) - 6); g.fillText("↑ PC2", sx(0) + 6, pad + 4);
  document.getElementById("legend").innerHTML = Object.values(CLUSTER).map(([code, name, n]) => `<span><i style="background:${SEG_COLOR[code]}"></i>${name} (${n.toLocaleString()})</span>`).join("");
})();
document.querySelectorAll(".issueForm").forEach(f => f.onsubmit = e => {
  e.preventDefault();
  ask(`이 세그먼트의 모든 회원에게 쿠폰을 발급할까요?`, () => f.submit());
});
</script>
</body>
</html>
