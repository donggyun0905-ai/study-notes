<%-- 오류 화면: 다른 JSP에서 예외가 나면 이곳으로 (errorPage) --%>
<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" isErrorPage="true" %>
<%
    String ctx = request.getContextPath() + "/moamall";
    if (exception != null) {
        // 학생은 Tomcat 콘솔에서 원인을 확인 (화면에는 자세한 오류를 보여 주지 않음)
        System.out.println("[moamall 오류] " + request.getRequestURI());
        exception.printStackTrace();
    }
    response.setStatus(500);
%>
<!DOCTYPE html>
<html lang="ko"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>잠시 후 다시 시도해 주세요 | 모아몰</title><link rel="stylesheet" href="<%= ctx %>/css/moamall.css"></head>
<body>
<div class="empty" style="padding-top:120px">
  <img src="<%= ctx %>/images/logo/logo_emblem.png" style="height:80px" alt="">
  <b>잠시 후 다시 시도해 주세요</b>
  <p class="small">요청을 처리하는 중에 문제가 생겼어요. 계속되면 고객센터(051-000-0000)로 알려 주세요.</p>
  <a class="btn p" href="<%= ctx %>/index.jsp">메인으로</a>
</div>
</body></html>
