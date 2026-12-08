<%@ page pageEncoding="UTF-8" %>
<%-- A01 세그먼트 실행: k 비교(엘보우 · 실루엣) → k 선택 → 실행 · 실행 이력 --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="inc/adminCheck.jsp" %>
<%
    String pageTitle = "세그먼트 실행", admMenu = "run";
    AdminSegmentMgr mgr = new AdminSegmentMgr();
    List<SegmentRunBean> runs = mgr.getRuns(10);
    String err = request.getParameter("err");
%>
<%@ include file="inc/adminTop.jsp" %>
<% if (err != null) { %><div class="alert err"><%= MUtil.h(err) %></div><% } %>

<div class="two">
  <!-- 1. k 비교 -->
  <section class="panel left" style="margin-top:0">
    <h2>1. 군집 개수(k) 비교 <button class="btn sm" id="elbowBtn" style="float:right" <%= aiAlive ? "" : "disabled" %>>k = 2~8 비교하기</button></h2>
    <p class="small">k를 늘리면 군집 안 거리(inertia)는 계속 줄어요. <b>줄어드는 폭이 갑자기 완만해지는 지점</b>(팔꿈치)과 <b>실루엣 점수</b>(−1~1, 클수록 잘 나뉨)를 함께 보고 정합니다.</p>
    <svg id="elbow" viewBox="0 0 640 260" width="100%" style="background:#fcf8fa;border-radius:8px"></svg>
    <div class="legend" style="margin-top:6px"><span><i style="background:#9F2E56"></i>inertia (선)</span><span><i style="background:#1D9E75"></i>실루엣 (막대)</span></div>
  </section>

  <!-- 2. 실행 -->
  <section class="panel right" style="margin-top:0;position:static">
    <h2>2. 세그먼트 계산</h2>
    <form method="post" action="<%= ctx %>/admin/segmentProc.jsp" data-once>
      <label class="lbl">군집 개수 k</label>
      <select class="inp" name="k"><% for (int k = 2; k <= 8; k++) { %><option <%= k == 5 ? "selected" : "" %>><%= k %></option><% } %></select>
      <p class="small">대상: 가정 회원 중 활동 중이고 주문이 1건 이상인 회원 · 특성 6개(최근성 · 횟수 · 금액 · 객단가 · 쿠폰 사용 비율 · 가입 기간)</p>
      <button class="btn p lg block" type="submit" <%= aiAlive ? "" : "disabled" %>>세그먼트 계산 시작</button>
      <% if (!aiAlive) { %><p class="msg-err">AI 서버가 꺼져 있어요. <code>python server.py</code>를 먼저 실행하세요.</p><% } %>
    </form>
  </section>
</div>

<!-- 3. 실행 이력 -->
<section class="panel">
  <h2>3. 실행 이력 <span class="small">최근 10건 · 사용자 화면은 가장 최근 DONE 결과를 씁니다</span></h2>
  <% if (runs.isEmpty()) { %><p class="small">아직 실행한 적이 없어요.</p><% } else { %>
  <table class="tbl">
    <tr><th>실행</th><th>일시</th><th>k</th><th>대상 회원</th><th>실루엣</th><th>PCA 설명력</th><th>상태</th><th></th></tr>
    <% for (SegmentRunBean r : runs) { %>
    <tr><td><b>#<%= r.getRunId() %></b></td><td><%= MUtil.ymd(r.getRunAt()) %> <%= String.format("%02d:%02d", r.getRunAt().getHour(), r.getRunAt().getMinute()) %></td>
      <td><%= r.getK() %></td><td><%= MUtil.won(r.getMemberCnt()) %>명</td>
      <td><%= "DONE".equals(r.getStatus()) ? String.format("%.3f", r.getSilhouette()) : "-" %></td>
      <td><%= "DONE".equals(r.getStatus()) ? Math.round(r.getExplainedRatio() * 100) + "%" : "-" %></td>
      <td><span class="st <%= r.getStatus() %>"><%= r.getStatus() %></span><%= r.getErrorMsg() != null ? "<div class='small'>" + MUtil.h(r.getErrorMsg()) + "</div>" : "" %></td>
      <td><% if ("DONE".equals(r.getStatus())) { %><a class="btn sm" href="<%= ctx %>/admin/segmentDashboard.jsp?run=<%= r.getRunId() %>">결과 보기</a><% } %></td></tr>
    <% } %>
  </table>
  <% } %>
</section>
<%@ include file="inc/adminBottom.jsp" %>
<script>
// 엘보우 그래프: inertia는 선, 실루엣은 막대 (SVG로 직접 그림 — 외부 라이브러리 없음)
document.getElementById("elbowBtn").onclick = async e => {
  const btn = e.target, svg = document.getElementById("elbow");
  btn.disabled = true; btn.textContent = "계산 중…";
  const r = await (await fetch(`${CTX}/admin/elbow.jsp`)).json();
  btn.disabled = false; btn.textContent = "다시 비교하기";
  if (!r.ok) { toast(r.error || "AI 서버 오류"); return; }
  const rows = r.rows, W = 640, H = 260, L = 50, R = 50, T = 24, B = 40;
  const x = i => L + i * (W - L - R) / (rows.length - 1);
  const maxI = Math.max(...rows.map(d => d.inertia));
  const yI = v => T + (1 - v / maxI) * (H - T - B);
  const yS = v => H - B - v * (H - T - B);             // 실루엣 0~1
  let s = "";
  rows.forEach((d, i) => {
    s += `<rect x="${x(i) - 14}" y="${yS(d.silhouette)}" width="28" height="${H - B - yS(d.silhouette)}" fill="#1D9E75" opacity=".35"/>`;
    s += `<text x="${x(i)}" y="${yS(d.silhouette) - 4}" text-anchor="middle" font-size="11" fill="#0F6E56">${d.silhouette}</text>`;
    s += `<text x="${x(i)}" y="${H - B + 18}" text-anchor="middle" font-size="12" font-weight="700">k=${d.k}</text>`;
  });
  s += `<polyline fill="none" stroke="#9F2E56" stroke-width="2.5" points="${rows.map((d, i) => x(i) + "," + yI(d.inertia)).join(" ")}"/>`;
  rows.forEach((d, i) => s += `<circle cx="${x(i)}" cy="${yI(d.inertia)}" r="4" fill="#9F2E56"/><text x="${x(i) + 6}" y="${yI(d.inertia) - 6}" font-size="10" fill="#701D48">${Math.round(d.inertia)}</text>`);
  svg.innerHTML = s;
};
</script>
</body>
</html>
