<%@ page pageEncoding="UTF-8" %>
<%-- U02 회원가입 --%>
<%@ include file="../inc/common.jsp" %>
<%
    String pageTitle = "회원가입", menu = "";
    if (idKey != null) { response.sendRedirect(ctx + "/index.jsp"); return; }
    String err = request.getParameter("err");
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap">
  <form method="post" action="<%= ctx %>/member/joinProc.jsp" id="joinForm" data-once>
  <div class="two" style="margin-top:24px">
    <div class="left">
      <div class="page-t" style="margin-top:0">회원가입 <span class="steps"><span class="on">① 정보 입력</span>›<span>② 가입 완료</span></span></div>
      <% if (err != null) { %><div class="alert err"><%= MUtil.h(err) %></div><% } %>

      <!-- 1. 회원 유형 -->
      <span class="lbl">회원 유형 <em>*</em></span>
      <div class="types">
        <label class="opt"><span><input type="radio" name="memberType" value="HOME" checked> <b>가정</b></span><span class="small">집에서 마실 생수를 주문해요</span></label>
        <label class="opt"><span><input type="radio" name="memberType" value="BIZ"> <b>사업자</b></span><span class="small">사무실 · 학원 · 병원 등 대량 주문</span></label>
      </div>

      <div style="display:grid;grid-template-columns:1fr 1fr;gap:0 18px">
        <!-- 2. 아이디 -->
        <div><span class="lbl">아이디 <em>*</em></span>
          <div style="display:flex;gap:6px"><input class="inp" name="id" id="id" maxlength="20" placeholder="영문 소문자 · 숫자 4~20자" required>
          <button type="button" class="btn sm g" id="idCheck" style="white-space:nowrap">중복 확인</button></div>
          <div id="idMsg" class="small"></div><input type="hidden" id="idOk" value="">
        </div>
        <div><span class="lbl">이름 <em>*</em></span><input class="inp" name="name" maxlength="30" required></div>
        <div id="bizRow" class="hide" style="grid-column:1 / 3"><span class="lbl">상호 <em>*</em></span><input class="inp" name="bizName" maxlength="50" placeholder="예: 센텀 바른치과"></div>
        <!-- 3. 비밀번호 -->
        <div><span class="lbl">비밀번호 <em>*</em></span><input class="inp" type="password" name="pw" id="pw" maxlength="20" required>
          <div class="small">영문 · 숫자 포함 8~20자</div></div>
        <div><span class="lbl">비밀번호 확인 <em>*</em></span><input class="inp" type="password" id="pw2" maxlength="20" required><div id="pwMsg"></div></div>
        <div><span class="lbl">휴대폰 <em>*</em></span><input class="inp" name="phone" placeholder="010-0000-0000" pattern="01[0-9]-?[0-9]{3,4}-?[0-9]{4}" required></div>
        <div><span class="lbl">이메일</span><input class="inp" type="email" name="email" maxlength="100"></div>
        <div><span class="lbl">성별</span>
          <label><input type="radio" name="gender" value="F"> 여</label> &nbsp; <label><input type="radio" name="gender" value="M"> 남</label> &nbsp;
          <label><input type="radio" name="gender" value="" checked> 선택 안 함</label></div>
        <div><span class="lbl">출생연도</span>
          <select class="inp" name="birthYear"><option value="">선택 안 함</option>
          <% for (int y = LocalDate.now().getYear() - 14; y >= 1940; y--) { %><option><%= y %></option><% } %></select></div>
      </div>

      <!-- 4. 주소 -->
      <span class="lbl">주소 <em>*</em></span>
      <div style="display:flex;gap:6px"><input class="inp" name="zipcode" id="zipcode" style="width:140px" readonly required placeholder="우편번호">
        <button type="button" class="btn sm g" id="findAddr">우편번호 검색</button></div>
      <input class="inp" name="address" id="address" style="margin-top:6px" readonly required placeholder="기본 주소">
      <input class="inp" name="addressDetail" style="margin-top:6px" maxlength="100" placeholder="상세 주소 (동 · 호수)">
      <input type="hidden" name="gu" id="gu">
      <div class="small" id="guMsg" style="margin-top:3px">구 · 군은 주소에서 자동으로 저장됩니다.</div>
    </div>

    <!-- 5. 약관 · 가입 -->
    <div class="right"><div class="box" style="margin-top:70px">
      <b>약관 동의</b>
      <div style="font-weight:800;padding:8px 0;border-bottom:1px solid #f0e6eb"><label><input type="checkbox" id="agreeAll"> 전체 동의</label></div>
      <div style="line-height:2.1;margin-top:6px">
        <label><input type="checkbox" class="agree" required> (필수) 이용약관</label><br>
        <label><input type="checkbox" class="agree" required> (필수) 개인정보 수집 · 이용</label><br>
        <label><input type="checkbox" class="agree" name="agreeAd" value="Y"> (선택) 쇼핑 혜택 알림</label>
      </div>
      <div class="freeship">가입하면 <b>첫 주문 3,000원 쿠폰</b>을 바로 드려요.</div>
      <button class="btn p lg block" type="submit" id="joinBtn">가입하기</button>
    </div></div>
  </div>
  </form>
</main>
<%@ include file="../inc/bottom.jsp" %>
<script src="https://t1.daumcdn.net/mapjsapi/bundle/postcode/prod/postcode.v2.js"></script>
<script>
const f = document.getElementById("joinForm");
// 사업자 선택 시 상호 입력칸 표시
f.querySelectorAll("[name=memberType]").forEach(r => r.onchange = () => {
  const biz = f.memberType.value === "BIZ";
  document.getElementById("bizRow").classList.toggle("hide", !biz);
  f.bizName.required = biz;
});
// 아이디 중복 확인 (AJAX) — 아이디를 바꾸면 다시 확인해야 함
const idMsg = document.getElementById("idMsg"), idOk = document.getElementById("idOk");
f.id.oninput = () => { idOk.value = ""; idMsg.textContent = ""; };
document.getElementById("idCheck").onclick = async () => {
  const id = f.id.value.trim();
  if (!/^[a-z0-9]{4,20}$/.test(id)) { idMsg.className = "msg-err"; idMsg.textContent = "영문 소문자 · 숫자 4~20자로 입력해 주세요."; return; }
  const r = await (await fetch(`${CTX}/member/idCheck.jsp?id=${encodeURIComponent(id)}`)).json();
  idOk.value = r.exists ? "" : id;
  idMsg.className = r.exists ? "msg-err" : "msg-ok";
  idMsg.textContent = r.exists ? "이미 사용 중인 아이디입니다." : "사용할 수 있는 아이디입니다.";
};
// 비밀번호 확인 (입력하는 즉시)
const pwMsg = document.getElementById("pwMsg");
const checkPw = () => {
  const ok = f.pw.value === document.getElementById("pw2").value;
  document.getElementById("pw2").classList.toggle("err", !ok);
  pwMsg.className = ok ? "msg-ok" : "msg-err";
  pwMsg.textContent = document.getElementById("pw2").value ? (ok ? "비밀번호가 일치합니다." : "비밀번호가 일치하지 않습니다.") : "";
};
f.pw.oninput = checkPw; document.getElementById("pw2").oninput = checkPw;
// 전체 동의
document.getElementById("agreeAll").onchange = e => document.querySelectorAll(".agree").forEach(c => c.checked = e.target.checked);
// 우편번호 검색 (다음 우편번호 API) → 구 · 군 자동 저장
document.getElementById("findAddr").onclick = () => new daum.Postcode({
  oncomplete: d => {
    f.zipcode.value = d.zonecode;
    f.address.value = d.roadAddress || d.jibunAddress;
    f.gu.value = d.sigungu;
    const busan = d.sido.startsWith("부산");
    document.getElementById("guMsg").innerHTML = busan ? `구 · 군: <b>${d.sigungu}</b>` : `<span class="msg-err">부산 외 지역은 배송 지역이 아닙니다.</span>`;
    if (!busan) f.zipcode.value = "";
  }
}).open();
// 제출 전 검사
f.addEventListener("submit", e => {
  const msg = !idOk.value ? "아이디 중복 확인을 해 주세요."
    : !/^(?=.*[a-zA-Z])(?=.*[0-9]).{8,20}$/.test(f.pw.value) ? "비밀번호는 영문 · 숫자를 포함해 8~20자로 입력해 주세요."
    : f.pw.value !== document.getElementById("pw2").value ? "비밀번호가 일치하지 않습니다." : "";
  if (msg) { e.preventDefault(); e.stopImmediatePropagation(); toast(msg); }
}, true);
</script>
</body>
</html>
