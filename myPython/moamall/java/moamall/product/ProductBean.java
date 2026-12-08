package moamall.product;

import moamall.common.MUtil;

/** 상품 (product 테이블 + 화면용 계산 값) */
public class ProductBean {
    private int productNo, categoryId, volumeMl, packQty, price, salePrice, stock;
    private String categoryName, name, image, description, subscribeYn, status;
    private double avgRating;   // 후기 평균 (review)
    private int reviewCnt;      // 후기 개수
    private int soldQty;        // 최근 30일 판매 수량

    public int getProductNo() { return productNo; }
    public void setProductNo(int v) { productNo = v; }
    public int getCategoryId() { return categoryId; }
    public void setCategoryId(int v) { categoryId = v; }
    public String getCategoryName() { return categoryName; }
    public void setCategoryName(String v) { categoryName = v; }
    public String getName() { return name; }
    public void setName(String v) { name = v; }
    public int getVolumeMl() { return volumeMl; }
    public void setVolumeMl(int v) { volumeMl = v; }
    public int getPackQty() { return packQty; }
    public void setPackQty(int v) { packQty = v; }
    public int getPrice() { return price; }
    public void setPrice(int v) { price = v; }
    public int getSalePrice() { return salePrice; }
    public void setSalePrice(int v) { salePrice = v; }
    public int getStock() { return stock; }
    public void setStock(int v) { stock = v; }
    public String getImage() { return image; }
    public void setImage(String v) { image = v; }
    public String getDescription() { return description; }
    public void setDescription(String v) { description = v; }
    public String getSubscribeYn() { return subscribeYn; }
    public void setSubscribeYn(String v) { subscribeYn = v; }
    public String getStatus() { return status; }
    public void setStatus(String v) { status = v; }
    public double getAvgRating() { return avgRating; }
    public void setAvgRating(double v) { avgRating = v; }
    public int getReviewCnt() { return reviewCnt; }
    public void setReviewCnt(int v) { reviewCnt = v; }
    public int getSoldQty() { return soldQty; }
    public void setSoldQty(int v) { soldQty = v; }

    // ── 화면용 계산 ──
    public int getRate() { return MUtil.rate(price, salePrice); }
    public boolean isSoldout() { return "SOLDOUT".equals(status) || stock <= 0; }
    public boolean isSubscribable() { return "Y".equals(subscribeYn) && !isSoldout(); }
    public boolean isMixed() { return name != null && name.contains("+"); }
    public String getUnitWord() { return name != null && name.contains("통") ? "통" : "병"; }

    /** 카드에 표시할 단위 가격 문구: "병당 582원" / "총 52병" / "" */
    public String getUnitText() {
        if (isMixed()) return "총 " + packQty + "병";
        if (volumeMl <= 0) return "";
        return getUnitWord() + "당 " + MUtil.won(MUtil.perUnit(salePrice, packQty)) + "원";
    }

    /** 정기배송 1개 가격 (5% 할인, 원 미만 버림) */
    public int getSubscribePrice() {
        return salePrice * 95 / 100;
    }

    /** 구매 가능한 최대 수량 */
    public int getMaxQty() {
        return Math.max(0, Math.min(stock, 99));
    }
}
