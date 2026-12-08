package moamall.member;

import java.time.LocalDateTime;

/** 회원 (member 테이블 한 행) */
public class MemberBean {
    private String memberId, pw, name, phone, email, gender;
    private Integer birthYear;
    private String memberType = "HOME", bizName, zipcode, address, addressDetail, gu;
    private String role = "USER", status = "ACTIVE";
    private LocalDateTime joinDate, lastLogin;

    public String getMemberId() { return memberId; }
    public void setMemberId(String v) { memberId = v; }
    public String getPw() { return pw; }
    public void setPw(String v) { pw = v; }
    public String getName() { return name; }
    public void setName(String v) { name = v; }
    public String getPhone() { return phone; }
    public void setPhone(String v) { phone = v; }
    public String getEmail() { return email; }
    public void setEmail(String v) { email = v; }
    public String getGender() { return gender; }
    public void setGender(String v) { gender = v; }
    public Integer getBirthYear() { return birthYear; }
    public void setBirthYear(Integer v) { birthYear = v; }
    public String getMemberType() { return memberType; }
    public void setMemberType(String v) { memberType = v; }
    public String getBizName() { return bizName; }
    public void setBizName(String v) { bizName = v; }
    public String getZipcode() { return zipcode; }
    public void setZipcode(String v) { zipcode = v; }
    public String getAddress() { return address; }
    public void setAddress(String v) { address = v; }
    public String getAddressDetail() { return addressDetail; }
    public void setAddressDetail(String v) { addressDetail = v; }
    public String getGu() { return gu; }
    public void setGu(String v) { gu = v; }
    public String getRole() { return role; }
    public void setRole(String v) { role = v; }
    public String getStatus() { return status; }
    public void setStatus(String v) { status = v; }
    public LocalDateTime getJoinDate() { return joinDate; }
    public void setJoinDate(LocalDateTime v) { joinDate = v; }
    public LocalDateTime getLastLogin() { return lastLogin; }
    public void setLastLogin(LocalDateTime v) { lastLogin = v; }

    /** 배송지 한 줄: (우편번호) 주소, 상세 주소 */
    public String getFullAddress() {
        return "(" + (zipcode == null ? "" : zipcode) + ") " + (address == null ? "" : address)
                + (addressDetail == null || addressDetail.isBlank() ? "" : ", " + addressDetail);
    }
}
