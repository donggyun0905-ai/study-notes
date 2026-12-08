# 02. EL과 JSTL — 스크립틀릿 없이 JSP 쓰기

스프링 부트로 넘어가기 직전, JSP에서 `<% %>` 자바 코드를 걷어내는 방법을 배웠습니다. 스프링 MVC에서 JSP 화면을 쓸 때 그대로 씁니다.
코드: [el_jstl](../el_jstl/)

> 폼 HTML(`beans.html`, `param1.html`, `param2.html`, `coreTag2.html`)은 있는데, 받는 쪽 JSP(`beans.jsp`, `param1.jsp`, `param2.jsp`, `coreTag2.jsp`)는 C 드라이브에 남아 있지 않았습니다. 아래 "받는 쪽" 코드는 노트용으로 쓴 예시입니다.

---

## 1. EL (Expression Language) — `${ }`

| 스크립틀릿 | EL |
|---|---|
| `<%= request.getParameter("id") %>` | `${param.id}` |
| `<%= request.getParameterValues("hobby")[0] %>` | `${paramValues.hobby[0]}` |
| `<%= session.getAttribute("idKey") %>` | `${sessionScope.idKey}` 또는 `${idKey}` |
| `<%= bean.getSiteName() %>` | `${bean.siteName}` (getter를 자동으로 부름) |

- `${idKey}`처럼 범위를 안 쓰면 page → request → session → application 순서로 찾음
- 값이 없으면 `null`이 아니라 **빈 문자열**로 출력 → JSP에서 `null`이 찍히던 문제가 사라짐

### 받는 쪽 예시

```jsp
<%-- param1.jsp : param1.html 의 id, pwd --%>
id : ${param.id}<br/>
pwd : ${param.pwd}

<%-- param2.jsp : 체크박스 hobby 여러 개 --%>
<c:forEach var="h" items="${paramValues.hobby}">${h} </c:forEach>
```

### 연산자 — operators.jsp

```jsp
<% pageContext.setAttribute("J", 31); pageContext.setAttribute("S", 8); %>
${J + S}   ${J / S}  → 3.875 (EL 나눗셈은 실수)
${J lt S}  ${J gt S}  ${S le P}  ${S ge P}  ${(10*10) eq 100}
${J > P and P < S}   ${not (J == P)}   ${(J == S) ? "같다" : "다르다"}
```

| 기호 | 글자 | 왜 글자를 쓰나 |
|---|---|---|
| `<` `>` `<=` `>=` | `lt` `gt` `le` `ge` | `<`, `>`가 HTML 태그와 헷갈림 |
| `==` `!=` | `eq` `ne` | |
| `&&` `\|\|` `!` | `and` `or` `not` | |

화면에 `${J + S}` 글자 자체를 보여 주려고 `&#36;{...}`(`$`의 HTML 코드)로 썼습니다.

## 2. JSTL — 태그로 if · for

```jsp
<%@ taglib prefix="c"   uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn"  uri="jakarta.tags.functions" %>
```

### core (c:)

```jsp
<c:set var="num" value="12345.678" />
<c:if test="${param.color == 'pink'}">핑크!</c:if>
<c:choose>
  <c:when test="${param.color == 'yellow'}">옐로우</c:when>
  <c:otherwise>그 외</c:otherwise>
</c:choose>
<c:forEach var="i" begin="1" end="5">반복 ${i}</c:forEach>
<c:forEach var="m" items="${list}">${m.name}</c:forEach>
```

`coreTag2.html`(id + 색 선택)을 받아 `c:choose`로 배경색을 바꾸는 실습입니다.

### fmt — jstl-test.jsp

```jsp
<fmt:setLocale value="ko_KR" />
<fmt:formatNumber value="${num}" pattern="#,##0.00" />     → 12,345.68
<fmt:formatDate value="${today}" pattern="yyyy-MM-dd" />
```

### functions (fn:) — functionsTags.jsp

`str = "JSPStudy :: the whole new world!"`

| 함수 | 결과 |
|---|---|
| `fn:length(str)` | 32 |
| `fn:substringAfter(str, "JSPStudy")` | ` :: the whole new world!` |
| `fn:substringBefore(str, "the")` | `JSPStudy :: ` |
| `fn:toUpperCase` / `toLowerCase` | 대/소문자 |
| `fn:replace(str, "JSP", "Android")` | `AndroidStudy :: ...` |
| `fn:indexOf(str, "the")` | 12 |
| `fn:contains(str, "jspstudy")` | **false** (대소문자 구분) |
| `fn:containsIgnoreCase(str, "jspstudy")` | true |
| `fn:trim("   http://...   ")` | 앞뒤 공백 제거 |

## 3. 다국어(i18n) — properties 파일

```properties
# Intro_ko.properties (한글은 \uXXXX 유니코드 이스케이프로 저장)
TITLE=\uD68C\uC0AC\uC18C\uAC1C          ← "회사소개"
# Intro_en.properties
TITLE=About Us
# note.properties
msg = {0}!!!                            ← {0}에 값을 끼워 넣음
```

```jsp
<fmt:setLocale value="${param.lang}" />      <%-- ko / en --%>
<fmt:setBundle basename="Intro" />           <%-- Intro_ko / Intro_en 자동 선택 --%>
<h2><fmt:message key="TITLE" /></h2>

<fmt:setBundle basename="note" var="n" />
<fmt:message bundle="${n}" key="msg"><fmt:param value="안녕" /></fmt:message>   → 안녕!!!
```

- 파일 이름 규칙: `기본이름_언어.properties`. 로케일에 맞는 파일이 없으면 기본 파일
- 한글을 `\uXXXX`로 쓴 이유: 옛 Java의 properties는 ISO-8859-1로 읽어서 한글이 깨짐 (Java 9+는 UTF-8도 읽지만, 이클립스 편집기가 자동으로 이스케이프함)
- 스프링 부트의 `messages.properties` + `MessageSource`가 같은 개념

## 4. ⚠ javax JSTL vs jakarta JSTL

`C:\springboot`에 두 세대의 jar가 같이 있었습니다.

| | 옛날 (Tomcat 9 이하, javax) | 지금 (Tomcat 10+, jakarta) |
|---|---|---|
| jar | `jstl.jar` + `standard.jar` | `jakarta.servlet.jsp.jstl-api-3.0.2.jar` + `jakarta.servlet.jsp.jstl-3.0.1.jar` |
| taglib uri | `http://java.sun.com/jsp/jstl/core` | `jakarta.tags.core` |

`functionsTags.jsp`는 옛 URI(`http://java.sun.com/jsp/jstl/...`)를, `jstl-test.jsp`는 새 URI를 씁니다. Tomcat 10/11 + jakarta jar 조합에서 태그가 그대로 화면에 찍히거나 "absolute uri cannot be resolved" 에러가 나면 **URI를 `jakarta.tags.*`로 바꾸고, 옛 jar를 빼는 것**부터 확인합니다. ([01_EJB에서_스프링부트까지](./01_EJB에서_스프링부트까지.md) 막간의 javax → jakarta 이야기)

---

## 이럴 땐 이렇게

| 하고 싶은 것 | 코드 |
|---|---|
| 파라미터 출력 | `${param.id}` |
| 체크박스 여러 값 | `<c:forEach items="${paramValues.hobby}" var="h">` |
| 조건 | `<c:if test="${...}">` / `<c:choose><c:when>` |
| 숫자 콤마 | `<fmt:formatNumber value="${n}" pattern="#,##0" />` |
| 문자열 포함 | `${fn:contains(s, 'x')}` |
| 화면 문구 다국어 | `fmt:setBundle` + `fmt:message` |
