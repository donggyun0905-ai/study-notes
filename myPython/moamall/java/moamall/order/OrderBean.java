package moamall.order;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/** 주문 (orders 테이블 + 목록 표시용 값) */
public class OrderBean {
    private int orderNo, totalAmount, discountAmount, deliveryFee, payAmount;
    private Integer subNo, couponIssueNo;
    private String memberId, orderType, payMethod, receiver, receiverPhone, address, requestMsg, status;
    private LocalDateTime orderDate;
    private String couponName;               // 사용한 쿠폰 이름 (상세 화면)
    private List<OrderItemBean> items = new ArrayList<>();

    public int getOrderNo() { return orderNo; }
    public void setOrderNo(int v) { orderNo = v; }
    public int getTotalAmount() { return totalAmount; }
    public void setTotalAmount(int v) { totalAmount = v; }
    public int getDiscountAmount() { return discountAmount; }
    public void setDiscountAmount(int v) { discountAmount = v; }
    public int getDeliveryFee() { return deliveryFee; }
    public void setDeliveryFee(int v) { deliveryFee = v; }
    public int getPayAmount() { return payAmount; }
    public void setPayAmount(int v) { payAmount = v; }
    public Integer getSubNo() { return subNo; }
    public void setSubNo(Integer v) { subNo = v; }
    public Integer getCouponIssueNo() { return couponIssueNo; }
    public void setCouponIssueNo(Integer v) { couponIssueNo = v; }
    public String getMemberId() { return memberId; }
    public void setMemberId(String v) { memberId = v; }
    public String getOrderType() { return orderType; }
    public void setOrderType(String v) { orderType = v; }
    public String getPayMethod() { return payMethod; }
    public void setPayMethod(String v) { payMethod = v; }
    public String getReceiver() { return receiver; }
    public void setReceiver(String v) { receiver = v; }
    public String getReceiverPhone() { return receiverPhone; }
    public void setReceiverPhone(String v) { receiverPhone = v; }
    public String getAddress() { return address; }
    public void setAddress(String v) { address = v; }
    public String getRequestMsg() { return requestMsg; }
    public void setRequestMsg(String v) { requestMsg = v; }
    public String getStatus() { return status; }
    public void setStatus(String v) { status = v; }
    public LocalDateTime getOrderDate() { return orderDate; }
    public void setOrderDate(LocalDateTime v) { orderDate = v; }
    public String getCouponName() { return couponName; }
    public void setCouponName(String v) { couponName = v; }
    public List<OrderItemBean> getItems() { return items; }
    public void setItems(List<OrderItemBean> v) { items = v; }

    public boolean isSubscribe() { return "SUBSCRIBE".equals(orderType); }

    /** 목록용 상품명: "스파클 2L 12병 × 2 외 1건" */
    public String getTitle() {
        if (items.isEmpty()) return "";
        OrderItemBean f = items.get(0);
        String t = f.getName() + (f.getQty() > 1 ? " × " + f.getQty() : "");
        return items.size() > 1 ? t + " 외 " + (items.size() - 1) + "건" : t;
    }
}
