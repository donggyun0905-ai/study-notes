package moamall.segment;

import java.time.LocalDateTime;

/** 세그먼트 실행 이력 (segment_run) */
public class SegmentRunBean {
    private int runId, k, memberCnt;
    private double inertia, silhouette, explainedRatio;
    private String targetType, status, errorMsg;
    private LocalDateTime runAt;

    public int getRunId() { return runId; }
    public void setRunId(int v) { runId = v; }
    public int getK() { return k; }
    public void setK(int v) { k = v; }
    public int getMemberCnt() { return memberCnt; }
    public void setMemberCnt(int v) { memberCnt = v; }
    public double getInertia() { return inertia; }
    public void setInertia(double v) { inertia = v; }
    public double getSilhouette() { return silhouette; }
    public void setSilhouette(double v) { silhouette = v; }
    public double getExplainedRatio() { return explainedRatio; }
    public void setExplainedRatio(double v) { explainedRatio = v; }
    public String getTargetType() { return targetType; }
    public void setTargetType(String v) { targetType = v; }
    public String getStatus() { return status; }
    public void setStatus(String v) { status = v; }
    public String getErrorMsg() { return errorMsg; }
    public void setErrorMsg(String v) { errorMsg = v; }
    public LocalDateTime getRunAt() { return runAt; }
    public void setRunAt(LocalDateTime v) { runAt = v; }
}
