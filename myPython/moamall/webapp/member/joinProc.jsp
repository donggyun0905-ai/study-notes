<%@ page pageEncoding="UTF-8" %>
<%-- 회원가입 처리: 서버에서 다시 검사 → 저장 → 첫 주문 쿠폰 발급 → 자동 로그인 --%>
<%@ include file="../inc/common.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/member/join.jsp"); return; }

    MemberBean m = new MemberBean();
    m.setMemberId(MUtil.nvl(request.getParameter("id"), "").trim());
    m.setPw(MUtil.nvl(request.getParameter("pw"), ""));
    m.setName(MUtil.nvl(request.getParameter("name"), "").trim());
    m.setPhone(MUtil.nvl(request.getParameter("phone"), "").replaceAll("[^0-9]", "").replaceFirst("(\\d{3})(\\d{3,4})(\\d{4})", "$1-$2-$3"));
    m.setEmail(MUtil.nvl(request.getParameter("email"), null));
    m.setGender(MUtil.nvl(request.getParameter("gender"), null));
    int by = MUtil.toInt(request.getParameter("birthYear"), 0);
    m.setBirthYear(by == 0 ? null : by);
    m.setMemberType("BIZ".equals(request.getParameter("memberType")) ? "BIZ" : "HOME");
    m.setBizName("BIZ".equals(m.getMemberType()) ? MUtil.nvl(request.getParameter("bizName"), "").trim() : null);
    m.setZipcode(request.getParameter("zipcode"));
    m.setAddress(request.getParameter("address"));
    m.setAddressDetail(request.getParameter("addressDetail"));
    m.setGu(request.getParameter("gu"));

    // 화면(JS)에서 검사했더라도 서버에서 한 번 더 검사 — 요청은 얼마든지 조작될 수 있음
    MemberMgr mgr = new MemberMgr();
    String err = null;
    if (!m.getMemberId().matches("[a-z0-9]{4,20}")) err = "아이디는 영문 소문자 · 숫자 4~20자예요.";
    else if (mgr.idExists(m.getMemberId())) err = "이미 사용 중인 아이디입니다.";
    else if (!m.getPw().matches("^(?=.*[a-zA-Z])(?=.*[0-9]).{8,20}$")) err = "비밀번호는 영문 · 숫자를 포함해 8~20자예요.";
    else if (m.getName().isEmpty()) err = "이름을 입력해 주세요.";
    else if (!m.getPhone().matches("01\\d-\\d{3,4}-\\d{4}")) err = "휴대폰 번호를 확인해 주세요.";
    else if (m.getAddress() == null || !m.getAddress().startsWith("부산")) err = "부산 지역 주소만 가입할 수 있어요.";
    else if ("BIZ".equals(m.getMemberType()) && m.getBizName().isEmpty()) err = "상호를 입력해 주세요.";

    if (err != null) {
        response.sendRedirect(ctx + "/member/join.jsp?err=" + java.net.URLEncoder.encode(err, "UTF-8"));
        return;
    }
    mgr.join(m);
    session.setAttribute("idKey", m.getMemberId());
    session.setAttribute("nameKey", m.getName());
    session.setAttribute("roleKey", "USER");
    session.setAttribute("flash", "가입을 환영해요! 첫 주문 3,000원 쿠폰을 드렸어요.");
    response.sendRedirect(ctx + "/couponList.jsp");
%>
