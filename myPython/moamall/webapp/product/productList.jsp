<%@ page pageEncoding="UTF-8" %>
<%-- U03 상품 목록 : cat · vol · sub · sort · q · page --%>
<%@ include file="../inc/common.jsp" %>
<%
    final int PER_PAGE = 12;
    ProductMgr mgr = new ProductMgr();
    Map<Integer, String> cats = mgr.getCategories();

    ProductMgr.Cond cond = new ProductMgr.Cond();
    cond.cat = MUtil.toInt(request.getParameter("cat"), 0);
    cond.vol = MUtil.toInt(request.getParameter("vol"), -1);
    cond.subOnly = "Y".equals(request.getParameter("sub"));
    cond.q = request.getParameter("q");
    cond.sort = MUtil.nvl(request.getParameter("sort"), "popular");
    int pageNo = Math.max(1, MUtil.toInt(request.getParameter("page"), 1));

    int total = mgr.getCount(cond);
    List<ProductBean> list = mgr.getList(cond, (pageNo - 1) * PER_PAGE, PER_PAGE);
    Map<Integer, Integer> vols = cond.cat >= 1 && cond.cat <= 3 ? mgr.getVolumeCounts(cond.cat) : new LinkedHashMap<>();

    String title = cond.q != null && !cond.q.isBlank() ? "'" + cond.q + "' 검색 결과"
            : cond.cat > 0 ? cats.get(cond.cat) : cond.subOnly ? "정기배송 상품" : "전체 상품";
    String pageTitle = title;
    String menu = cond.cat > 0 ? cats.get(cond.cat) : cond.subOnly ? "정기배송" : "";

    // 현재 조건을 유지한 채 하나만 바꾼 주소를 만든다 (필터 상태를 URL로 유지)
    String q = cond.q == null ? "" : java.net.URLEncoder.encode(cond.q, "UTF-8");
    String base = ctx + "/product/productList.jsp?cat=" + cond.cat + "&q=" + q;
    String withVol = base + (cond.subOnly ? "&sub=Y" : "") + "&sort=" + cond.sort + "&vol=";
    String withSort = base + (cond.subOnly ? "&sub=Y" : "") + "&vol=" + cond.vol + "&sort=";
    String withSub = base + "&vol=" + cond.vol + "&sort=" + cond.sort + (cond.subOnly ? "" : "&sub=Y");
    String withPage = withSort + cond.sort + "&page=";
%>
<%@ include file="../inc/top.jsp" %>
<main class="wrap">
  <div class="crumb">홈 › <%= MUtil.h(title) %></div>
  <div style="display:flex;align-items:baseline;gap:10px;margin-top:4px">
    <h1 style="font-size:26px;margin:0"><%= MUtil.h(title) %></h1><span class="small"><%= total %>개 상품</span>
  </div>

  <!-- 1. 용량 필터 · 2. 정기배송 필터 -->
  <div class="box filter">
    <% if (!vols.isEmpty()) { %>
      <b style="width:50px">용량</b>
      <a class="chip <%= cond.vol < 0 ? "on" : "" %>" href="<%= withVol %>-1">전체</a>
      <% for (Map.Entry<Integer, Integer> v : vols.entrySet()) { %>
        <a class="chip <%= cond.vol == v.getKey() ? "on" : "" %>" href="<%= withVol + v.getKey() %>"><%= v.getKey() == 0 ? "혼합 세트" : MUtil.volText(v.getKey()) %> <%= v.getValue() %></a>
      <% } %>
    <% } else { %>
      <b>카테고리</b>
      <% for (Map.Entry<Integer, String> c : cats.entrySet()) { %><a class="chip" href="<%= ctx %>/product/productList.jsp?cat=<%= c.getKey() %>"><%= c.getValue() %></a><% } %>
    <% } %>
    <span style="flex:1"></span>
    <a href="<%= withSub %>"><input type="checkbox" <%= cond.subOnly ? "checked" : "" %> onclick="return false"> 정기배송 가능 상품만</a>
  </div>

  <!-- 3. 정렬 -->
  <div class="sorts">
    <% String[][] sorts = {{"popular", "인기순"}, {"price", "낮은 가격순"}, {"unit", "병당 가격순"}, {"rate", "할인율순"}, {"new", "신상품순"}};
       for (String[] s : sorts) { %>
      <a class="<%= s[0].equals(cond.sort) ? "on" : "" %>" href="<%= withSort + s[0] %>"><%= s[1] %></a>
    <% } %>
  </div>

  <!-- 4. 상품 카드 -->
  <% if (list.isEmpty()) { %>
    <div class="empty"><b>조건에 맞는 상품이 없어요</b><a class="btn" href="<%= ctx %>/product/productList.jsp?cat=<%= cond.cat %>">필터 초기화</a></div>
  <% } else { %>
    <div class="grid4"><% for (ProductBean p : list) { %><%= card(ctx, p, 0) %><% } %></div>
    <!-- 5. 페이징 -->
    <%= pager(withPage, pageNo, total, PER_PAGE) %>
  <% } %>
</main>
<%@ include file="../inc/bottom.jsp" %>
</body>
</html>
