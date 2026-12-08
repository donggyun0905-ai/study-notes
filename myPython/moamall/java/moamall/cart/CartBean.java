package moamall.cart;

import moamall.product.ProductBean;

/** 장바구니 한 줄 (cart + 상품 정보) */
public class CartBean {
    private int cartNo, qty;
    private ProductBean product;

    public int getCartNo() { return cartNo; }
    public void setCartNo(int v) { cartNo = v; }
    public int getQty() { return qty; }
    public void setQty(int v) { qty = v; }
    public ProductBean getProduct() { return product; }
    public void setProduct(ProductBean v) { product = v; }

    /** 판매가 × 수량 */
    public int getAmount() {
        return product.getSalePrice() * qty;
    }

    /** 주문 가능 여부 (품절 · 재고 부족이면 false) */
    public boolean isOrderable() {
        return !product.isSoldout() && qty <= product.getStock();
    }
}
