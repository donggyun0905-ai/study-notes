<%@ page pageEncoding="UTF-8" %>
<%-- 주문 처리: 금액을 DB 가격으로 다시 계산해 한 트랜잭션으로 저장 → 주문 완료 화면으로 redirect --%>
<%@ include file="../inc/common.jsp" %>
<%@ include file="../inc/loginCheck.jsp" %>
<%
    if (notPost(request)) { response.sendRedirect(ctx + "/order/cart.jsp"); return; }

    OrderMgr.Request req = new OrderMgr.Request();
    req.memberId = idKey;
    String[] cartParams = request.getParameterValues("cartNo");
    if (cartParams != null) {
        for (String s : cartParams) req.cartNos.add(MUtil.toInt(s, 0));
        // 장바구니에서 온 주문: 수량도 DB의 장바구니 값을 사용
        for (CartBean c : new CartMgr().getListByNos(idKey, req.cartNos))
            req.items.add(new int[]{c.getProduct().getProductNo(), c.getQty()});
    } else {
        req.items.add(new int[]{MUtil.toInt(request.getParameter("no"), 0), MUtil.toInt(request.getParameter("qty"), 1)});
    }
    req.couponIssueNo = MUtil.toInt(request.getParameter("couponIssueNo"), 0);
    String pm = request.getParameter("payMethod");
    req.payMethod = "BANK".equals(pm) || "SIMPLE".equals(pm) ? pm : "CARD";
    req.receiver = MUtil.nvl(request.getParameter("receiver"), "").trim();
    req.receiverPhone = MUtil.nvl(request.getParameter("receiverPhone"), "").trim();
    req.address = MUtil.nvl(request.getParameter("address"), "").trim();
    req.requestMsg = MUtil.nvl(request.getParameter("requestMsg"), "").trim();

    String err = null;
    if (req.receiver.isEmpty() || req.receiverPhone.isEmpty() || req.address.isEmpty()) err = "배송지 정보를 모두 입력해 주세요.";
    else if (!req.address.contains("부산")) err = "부산 지역만 배송할 수 있어요.";

    if (err == null) {
        try {
            int orderNo = new OrderMgr().createOrder(req);
            response.sendRedirect(ctx + "/order/orderDone.jsp?no=" + orderNo);   // 새로고침해도 다시 주문되지 않음
            return;
        } catch (OrderException e) {
            err = e.getMessage();
        }
    }
    response.sendRedirect(ctx + "/order/cart.jsp?msg=" + java.net.URLEncoder.encode(err, "UTF-8"));
%>
