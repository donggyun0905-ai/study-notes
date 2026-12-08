package moamall.common;

import java.text.DecimalFormat;
import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.TextStyle;
import java.util.Locale;

/** 화면에서 자주 쓰는 도우미 함수 모음 (모두 static) */
public class MUtil {

    public static final int FREE_SHIP_MIN = 30000;   // 무료배송 기준 금액
    public static final int DELIVERY_FEE = 3000;     // 기본 배송비
    public static final int ARRIVAL_CUTOFF_HOUR = 15; // 오후 3시 전 주문 → 내일 도착

    private static final DecimalFormat WON = new DecimalFormat("#,###");

    /** HTML 이스케이프: 사용자가 입력한 글자를 화면에 출력할 때 반드시 사용 (XSS 방지) */
    public static String h(String s) {
        if (s == null) return "";
        StringBuilder sb = new StringBuilder(s.length() + 16);
        for (char c : s.toCharArray()) {
            switch (c) {
                case '<': sb.append("&lt;"); break;
                case '>': sb.append("&gt;"); break;
                case '&': sb.append("&amp;"); break;
                case '"': sb.append("&quot;"); break;
                case '\'': sb.append("&#39;"); break;
                default: sb.append(c);
            }
        }
        return sb.toString();
    }

    /** 자바스크립트 문자열 안에 넣을 때 (JSON 응답 등) */
    public static String js(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "")
                .replace("<", "\\u003c").replace(">", "\\u003e");
    }

    /** 12345 → "12,345" */
    public static String won(long v) {
        return WON.format(v);
    }

    /** 문자열 → 정수 (비어 있거나 숫자가 아니면 기본값) */
    public static int toInt(String s, int def) {
        if (s == null) return def;
        try {
            return Integer.parseInt(s.trim());
        } catch (NumberFormatException e) {
            return def;
        }
    }

    public static String nvl(String s, String def) {
        return (s == null || s.isBlank()) ? def : s;
    }

    /** 배송비: 상품 금액(할인 후) 3만 원 미만이면 3,000원 */
    public static int deliveryFee(int goodsAmount) {
        return goodsAmount >= FREE_SHIP_MIN || goodsAmount <= 0 ? 0 : DELIVERY_FEE;
    }

    /** 할인율(%) = (정가 - 판매가) / 정가, 반올림 */
    public static int rate(int price, int salePrice) {
        if (price <= 0 || price <= salePrice) return 0;
        return (int) Math.round((price - salePrice) * 100.0 / price);
    }

    /** 병당 가격 = 판매가 ÷ 병 수 (원 미만 버림) */
    public static int perUnit(int salePrice, int packQty) {
        return packQty <= 0 ? salePrice : salePrice / packQty;
    }

    /** 세그먼트 코드 → 고객 화면용 이름 (이탈 위험을 그대로 보여 주지 않음) */
    public static String segLabel(String code) {
        if (code == null) return "";
        switch (code) {
            case "VIP": return "VIP";
            case "NORMAL": return "단골";
            case "BARGAIN": return "알뜰 쇼퍼";
            case "NEW": return "새내기";
            case "CHURN": return "다시 만나요";
            default: return code;
        }
    }

    /** 주문 상태 → 한글 */
    public static String orderStatus(String s) {
        if (s == null) return "";
        switch (s) {
            case "PAID": return "결제 완료";
            case "SHIPPING": return "배송 중";
            case "DONE": return "배송 완료";
            case "CANCEL": return "취소";
            default: return s;
        }
    }

    public static String payMethod(String s) {
        if (s == null) return "";
        switch (s) {
            case "CARD": return "신용·체크카드";
            case "BANK": return "무통장입금";
            case "SIMPLE": return "간편결제";
            default: return s;
        }
    }

    /** 도착 예정일: 오후 3시 전이면 다음 날, 이후면 모레. 일요일은 건너뜀 */
    public static LocalDate arrivalDate(LocalDateTime orderTime) {
        LocalDate d = orderTime.toLocalDate().plusDays(orderTime.getHour() < ARRIVAL_CUTOFF_HOUR ? 1 : 2);
        if (d.getDayOfWeek() == DayOfWeek.SUNDAY) d = d.plusDays(1);
        return d;
    }

    /** 2026-11-05 → "11월 5일(목)" */
    public static String md(LocalDate d) {
        if (d == null) return "";
        return d.getMonthValue() + "월 " + d.getDayOfMonth() + "일("
                + d.getDayOfWeek().getDisplayName(TextStyle.SHORT, Locale.KOREAN) + ")";
    }

    /** 2026-11-05 → "2026.11.05" */
    public static String ymd(LocalDate d) {
        if (d == null) return "";
        return String.format("%d.%02d.%02d", d.getYear(), d.getMonthValue(), d.getDayOfMonth());
    }

    public static String ymd(LocalDateTime t) {
        return t == null ? "" : ymd(t.toLocalDate());
    }

    /** 후기 작성자 아이디 가리기: moa1 → moa*** */
    public static String maskId(String id) {
        if (id == null) return "";
        return (id.length() <= 3 ? id.substring(0, 1) : id.substring(0, 3)) + "***";
    }

    /** 용량 표기: 2000 → "2L", 500 → "500ml", 18900 → "18.9L" */
    public static String volText(int ml) {
        if (ml <= 0) return "혼합";
        if (ml >= 1000) {
            double l = ml / 1000.0;
            return (l == Math.floor(l) ? String.valueOf((int) l) : String.valueOf(l)) + "L";
        }
        return ml + "ml";
    }

    /** 별점 문자열 ★★★★☆ */
    public static String stars(double rating) {
        int full = (int) Math.round(rating);
        StringBuilder sb = new StringBuilder();
        for (int i = 1; i <= 5; i++) sb.append(i <= full ? "★" : "☆");
        return sb.toString();
    }
}
