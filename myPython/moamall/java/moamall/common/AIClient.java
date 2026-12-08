package moamall.common;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

/**
 * Python AI 서버(Flask, 5001) 호출 — Java 11+ HttpClient
 * 실패해도 예외를 화면까지 올리지 않고 null을 돌려준다 (AI 서버가 꺼져 있어도 쇼핑몰은 동작)
 */
public class AIClient {

    public static final String AI_URL = env("MOAMALL_AI_URL", "http://localhost:5001");

    private static final HttpClient HTTP = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(3))
            .build();

    /** 마지막 실패 이유 (화면 안내용) */
    private static volatile String lastError = "";

    private static String env(String key, String def) {
        String v = System.getenv(key);
        return (v == null || v.isBlank()) ? def : v;
    }

    public static String getLastError() {
        return lastError;
    }

    /** POST 요청 → 응답 본문(JSON 문자열), 실패 시 null */
    public static String post(String path, int timeoutSec) {
        return send(HttpRequest.newBuilder(URI.create(AI_URL + path))
                .timeout(Duration.ofSeconds(timeoutSec))
                .POST(HttpRequest.BodyPublishers.noBody()).build());
    }

    /** GET 요청 → 응답 본문, 실패 시 null */
    public static String get(String path, int timeoutSec) {
        return send(HttpRequest.newBuilder(URI.create(AI_URL + path))
                .timeout(Duration.ofSeconds(timeoutSec)).GET().build());
    }

    private static String send(HttpRequest req) {
        try {
            HttpResponse<String> res = HTTP.send(req, HttpResponse.BodyHandlers.ofString());
            lastError = res.statusCode() == 200 ? "" : "AI 서버 응답 " + res.statusCode() + ": " + res.body();
            return res.body();          // 200이 아니어도 본문(JSON 오류)은 돌려줌 → 호출한 쪽이 "ok"를 확인
        } catch (Exception e) {
            lastError = "AI 서버에 연결할 수 없어요 (" + AI_URL + "). server.py가 실행 중인지 확인하세요.";
            System.out.println("[AIClient] 호출 실패: " + req.uri() + " → " + e);
            return null;
        }
    }

    /** AI 서버가 살아 있는지 (관리자 화면 상태 표시) */
    public static boolean isAlive() {
        String body = get("/health", 3);
        return body != null && body.contains("\"ok\":true");
    }

    /** 아주 단순한 JSON 숫자 꺼내기: {"run_id": 7} → 7 (없으면 0). 라이브러리 없이 쓰기 위한 수업용 도우미 */
    public static int jsonInt(String json, String key) {
        if (json == null) return 0;
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("\"" + key + "\"\\s*:\\s*(\\d+)").matcher(json);
        return m.find() ? Integer.parseInt(m.group(1)) : 0;
    }

    /** {"error": "..."} 값 꺼내기 */
    public static String jsonStr(String json, String key) {
        if (json == null) return null;
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("\"" + key + "\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"").matcher(json);
        return m.find() ? m.group(1) : null;
    }
}
