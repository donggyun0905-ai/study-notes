<%-- 장바구니 처리 (AJAX → JSON) : mode = add · qty · del · delSoldout --%>
<%@ page contentType="application/json; charset=UTF-8" pageEncoding="UTF-8"
    import="java.util.*, moamall.common.MUtil, moamall.cart.CartMgr" %>
<%
    request.setCharacterEncoding("UTF-8");
    String idKey = (String) session.getAttribute("idKey");
    if (!"POST".equalsIgnoreCase(request.getMethod())) {
        response.setStatus(405);
        out.print("{\"ok\":false,\"msg\":\"잘못된 요청이에요.\"}");
        return;
    }
    if (idKey == null) {
        out.print("{\"ok\":false,\"login\":true,\"msg\":\"로그인이 필요한 서비스예요.\"}");
        return;
    }
    CartMgr mgr = new CartMgr();
    String mode = MUtil.nvl(request.getParameter("mode"), "");
    String msg = null;
    switch (mode) {
        case "add":
            msg = mgr.add(idKey, MUtil.toInt(request.getParameter("no"), 0), MUtil.toInt(request.getParameter("qty"), 1));
            break;
        case "qty":
            mgr.updateQty(idKey, MUtil.toInt(request.getParameter("cartNo"), 0), MUtil.toInt(request.getParameter("qty"), 1));
            break;
        case "del":
            List<Integer> nos = new ArrayList<>();
            for (String s : MUtil.nvl(request.getParameter("cartNo"), "").split(",")) {
                int n = MUtil.toInt(s, 0);
                if (n > 0) nos.add(n);
            }
            mgr.delete(idKey, nos);
            break;
        case "delSoldout":
            mgr.deleteSoldout(idKey);
            break;
        default:
            msg = "잘못된 요청이에요.";
    }
%>
{"ok": <%= msg == null %>, "count": <%= mgr.getCount(idKey) %>, "msg": "<%= MUtil.js(msg) %>"}
