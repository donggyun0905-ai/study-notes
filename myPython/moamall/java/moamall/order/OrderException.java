package moamall.order;

/** 주문 처리 중 고객에게 안내해야 하는 상황 (품절, 재고 부족, 쿠폰 조건 미달 등) */
public class OrderException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderException(String message) {
        super(message);
    }
}
