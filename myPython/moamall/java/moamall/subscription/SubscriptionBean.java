package moamall.subscription;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;

import moamall.common.MUtil;

/** 정기배송 (subscription + 상품 정보) */
public class SubscriptionBean {
    private int subNo, productNo, qty, cycleWeeks, discountRate, salePrice;
    private String memberId, status, productName, image;
    private LocalDate nextDate, startDate, endDate;

    public int getSubNo() { return subNo; }
    public void setSubNo(int v) { subNo = v; }
    public int getProductNo() { return productNo; }
    public void setProductNo(int v) { productNo = v; }
    public int getQty() { return qty; }
    public void setQty(int v) { qty = v; }
    public int getCycleWeeks() { return cycleWeeks; }
    public void setCycleWeeks(int v) { cycleWeeks = v; }
    public int getDiscountRate() { return discountRate; }
    public void setDiscountRate(int v) { discountRate = v; }
    public int getSalePrice() { return salePrice; }
    public void setSalePrice(int v) { salePrice = v; }
    public String getMemberId() { return memberId; }
    public void setMemberId(String v) { memberId = v; }
    public String getStatus() { return status; }
    public void setStatus(String v) { status = v; }
    public String getProductName() { return productName; }
    public void setProductName(String v) { productName = v; }
    public String getImage() { return image; }
    public void setImage(String v) { image = v; }
    public LocalDate getNextDate() { return nextDate; }
    public void setNextDate(LocalDate v) { nextDate = v; }
    public LocalDate getStartDate() { return startDate; }
    public void setStartDate(LocalDate v) { startDate = v; }
    public LocalDate getEndDate() { return endDate; }
    public void setEndDate(LocalDate v) { endDate = v; }

    // ── 회당 금액 (주문 금액 규칙과 동일) ──
    public int getGoods() { return salePrice * qty; }
    public int getDiscount() { return getGoods() * discountRate / 100; }
    public int getFee() { return MUtil.deliveryFee(getGoods()); }
    public int getPayPerDelivery() { return getGoods() - getDiscount() + getFee(); }

    /** 다음 배송일까지 남은 일수 */
    public long getDaysToNext() {
        return nextDate == null ? -1 : ChronoUnit.DAYS.between(LocalDate.now(), nextDate);
    }

    /** 변경 · 건너뛰기 가능 여부 (배송 3일 전부터는 준비 중이라 불가) */
    public boolean isChangeable() {
        return "ACTIVE".equals(status) && getDaysToNext() >= 3;
    }

    public String getStatusText() {
        switch (status) {
            case "ACTIVE": return "이용 중";
            case "PAUSE": return "일시정지";
            default: return "해지";
        }
    }
}
