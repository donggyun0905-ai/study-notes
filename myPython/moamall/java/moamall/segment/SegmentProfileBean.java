package moamall.segment;

import moamall.common.MUtil;

/** 실행별 세그먼트 요약 (segment_profile) — 평균값은 모두 원래 단위 */
public class SegmentProfileBean {
    private int runId, clusterNo, memberCnt, issuedCnt;
    private String segCode, segName, message, couponName;
    private double avgRecency, avgFrequency, avgMonetary, avgAmount, avgCoupon, avgTenure;

    public int getRunId() { return runId; }
    public void setRunId(int v) { runId = v; }
    public int getClusterNo() { return clusterNo; }
    public void setClusterNo(int v) { clusterNo = v; }
    public int getMemberCnt() { return memberCnt; }
    public void setMemberCnt(int v) { memberCnt = v; }
    public int getIssuedCnt() { return issuedCnt; }
    public void setIssuedCnt(int v) { issuedCnt = v; }
    public String getSegCode() { return segCode; }
    public void setSegCode(String v) { segCode = v; }
    public String getSegName() { return segName; }
    public void setSegName(String v) { segName = v; }
    public String getMessage() { return message; }
    public void setMessage(String v) { message = v; }
    public String getCouponName() { return couponName; }
    public void setCouponName(String v) { couponName = v; }
    public double getAvgRecency() { return avgRecency; }
    public void setAvgRecency(double v) { avgRecency = v; }
    public double getAvgFrequency() { return avgFrequency; }
    public void setAvgFrequency(double v) { avgFrequency = v; }
    public double getAvgMonetary() { return avgMonetary; }
    public void setAvgMonetary(double v) { avgMonetary = v; }
    public double getAvgAmount() { return avgAmount; }
    public void setAvgAmount(double v) { avgAmount = v; }
    public double getAvgCoupon() { return avgCoupon; }
    public void setAvgCoupon(double v) { avgCoupon = v; }
    public double getAvgTenure() { return avgTenure; }
    public void setAvgTenure(double v) { avgTenure = v; }

    /** 관리자 화면은 원래 코드 그대로, 고객 화면은 MUtil.segLabel() */
    public String getCustomerLabel() { return MUtil.segLabel(segCode); }
}
