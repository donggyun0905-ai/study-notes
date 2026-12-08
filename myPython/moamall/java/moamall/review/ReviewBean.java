package moamall.review;

import java.time.LocalDateTime;

/** 상품 후기 (review 테이블) */
public class ReviewBean {
    private int reviewNo, productNo, orderNo, rating;
    private String memberId, content, productName;
    private LocalDateTime regDate;

    public int getReviewNo() { return reviewNo; }
    public void setReviewNo(int v) { reviewNo = v; }
    public int getProductNo() { return productNo; }
    public void setProductNo(int v) { productNo = v; }
    public int getOrderNo() { return orderNo; }
    public void setOrderNo(int v) { orderNo = v; }
    public int getRating() { return rating; }
    public void setRating(int v) { rating = v; }
    public String getMemberId() { return memberId; }
    public void setMemberId(String v) { memberId = v; }
    public String getContent() { return content; }
    public void setContent(String v) { content = v; }
    public String getProductName() { return productName; }
    public void setProductName(String v) { productName = v; }
    public LocalDateTime getRegDate() { return regDate; }
    public void setRegDate(LocalDateTime v) { regDate = v; }
}
