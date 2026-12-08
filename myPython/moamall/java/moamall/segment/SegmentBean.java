package moamall.segment;

import java.time.LocalDateTime;

import moamall.common.MUtil;

/** 회원의 최근 세그먼트 결과 (segment_profile + segment_run) */
public class SegmentBean {
    private String segCode, segName, message;
    private int runId;
    private LocalDateTime runAt;

    public String getSegCode() { return segCode; }
    public void setSegCode(String v) { segCode = v; }
    public String getSegName() { return segName; }
    public void setSegName(String v) { segName = v; }
    public String getMessage() { return message; }
    public void setMessage(String v) { message = v; }
    public int getRunId() { return runId; }
    public void setRunId(int v) { runId = v; }
    public LocalDateTime getRunAt() { return runAt; }
    public void setRunAt(LocalDateTime v) { runAt = v; }

    /** 고객 화면용 이름 (CHURN → "다시 만나요") */
    public String getLabel() { return MUtil.segLabel(segCode); }
}
