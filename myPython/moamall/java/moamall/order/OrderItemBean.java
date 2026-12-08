package moamall.order;

/** 주문 상품 (order_item + 상품 이름·이미지 · 후기 작성 여부) */
public class OrderItemBean {
    private int itemNo, orderNo, productNo, qty, unitPrice, amount;
    private String name, image;
    private boolean reviewed;

    public OrderItemBean() { }

    public OrderItemBean(int productNo, String name, int qty, int unitPrice) {
        this.productNo = productNo;
        this.name = name;
        this.qty = qty;
        this.unitPrice = unitPrice;
        this.amount = unitPrice * qty;
    }

    public int getItemNo() { return itemNo; }
    public void setItemNo(int v) { itemNo = v; }
    public int getOrderNo() { return orderNo; }
    public void setOrderNo(int v) { orderNo = v; }
    public int getProductNo() { return productNo; }
    public void setProductNo(int v) { productNo = v; }
    public int getQty() { return qty; }
    public void setQty(int v) { qty = v; }
    public int getUnitPrice() { return unitPrice; }
    public void setUnitPrice(int v) { unitPrice = v; }
    public int getAmount() { return amount; }
    public void setAmount(int v) { amount = v; }
    public String getName() { return name; }
    public void setName(String v) { name = v; }
    public String getImage() { return image; }
    public void setImage(String v) { image = v; }
    public boolean isReviewed() { return reviewed; }
    public void setReviewed(boolean v) { reviewed = v; }
}
