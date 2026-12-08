package moamall.coupon;

import java.time.LocalDateTime;

import moamall.common.MUtil;

/** 회원이 받은 쿠폰 (coupon_issue + coupon) */
public class CouponBean {
    private int issueNo, couponId, discountValue, minAmount;
    private String couponName, segCode, discountType, usedYn;
    private Integer usedOrderNo, runId;
    private LocalDateTime issuedAt, expireAt;

    public int getIssueNo() { return issueNo; }
    public void setIssueNo(int v) { issueNo = v; }
    public int getCouponId() { return couponId; }
    public void setCouponId(int v) { couponId = v; }
    public int getDiscountValue() { return discountValue; }
    public void setDiscountValue(int v) { discountValue = v; }
    public int getMinAmount() { return minAmount; }
    public void setMinAmount(int v) { minAmount = v; }
    public String getCouponName() { return couponName; }
    public void setCouponName(String v) { couponName = v; }
    public String getSegCode() { return segCode; }
    public void setSegCode(String v) { segCode = v; }
    public String getDiscountType() { return discountType; }
    public void setDiscountType(String v) { discountType = v; }
    public String getUsedYn() { return usedYn; }
    public void setUsedYn(String v) { usedYn = v; }
    public Integer getUsedOrderNo() { return usedOrderNo; }
    public void setUsedOrderNo(Integer v) { usedOrderNo = v; }
    public Integer getRunId() { return runId; }
    public void setRunId(Integer v) { runId = v; }
    public LocalDateTime getIssuedAt() { return issuedAt; }
    public void setIssuedAt(LocalDateTime v) { issuedAt = v; }
    public LocalDateTime getExpireAt() { return expireAt; }
    public void setExpireAt(LocalDateTime v) { expireAt = v; }

    /**
     * 이 쿠폰으로 할인되는 금액
     * @param goods 상품 금액 합계, @param fee 배송비
     * @return 할인 금액 (조건 미달이면 0)
     */
    public int discountFor(int goods, int fee) {
        if (goods < minAmount) return 0;
        switch (discountType) {
            case "RATE": return goods * discountValue / 100;      // 원 미만 버림
            case "AMOUNT": return Math.min(discountValue, goods);
            case "FREESHIP": return fee;
            default: return 0;
        }
    }

    /** 쿠폰 앞면 큰 글자: "15%" · "3,000원" · "무료배송" */
    public String getBigText() {
        switch (discountType) {
            case "RATE": return discountValue + "%";
            case "AMOUNT": return MUtil.won(discountValue) + "원";
            default: return "무료배송";
        }
    }

    /** 만료까지 남은 일수 (오늘 만료면 0) */
    public long getDaysLeft() {
        return java.time.Duration.between(LocalDateTime.now(), expireAt).toDays();
    }
}
