# 00. STS 설치 · 첫 스프링 부트 프로젝트 · Lombok 연결

수업 화면 캡처: [sts_설치화면](../sts_설치화면/) · 교안: `Lombok_STS_연결_가이드.pdf` (Lombok 1.18.48, STS 4.x/5.x)

---

## 1. STS(Spring Tools for Eclipse) 실행 — workspace 선택

![workspace](../sts_설치화면/01_workspace선택.jpg)

- workspace = 프로젝트들이 저장될 폴더. 수업에서는 `C:\SpringBoot`
- "Use this as the default and do not ask again" 체크 → 다음부터 안 물어봄

## 2. 새 프로젝트 — Spring Starter Project

`File → New → Spring Starter Project` (내부적으로 start.spring.io = **Spring Initializr** 사용)

![menu](../sts_설치화면/02_SpringStarterProject.jpg)

![settings](../sts_설치화면/03_프로젝트설정.jpg)

| 항목 | 수업 값 | 의미 |
|---|---|---|
| Name / Artifact | `boot01` | 프로젝트 이름 |
| Type | **Maven** | 빌드 도구 (`pom.xml`). Gradle도 가능 |
| Packaging | War | JSP를 쓸 거라 War (JSP 안 쓰면 보통 Jar) |
| Java Version | **17** | 부트 3.x 이상은 Java 17 이상 필수 |
| Group / Package | `com.dita` | 기본 패키지. 메인 클래스가 여기 생기고, **이 패키지 아래만 자동 스캔**됨 |

## 3. 의존성(스타터) 고르기

![deps](../sts_설치화면/04_의존성선택.jpg)

| 선택 | 하는 일 |
|---|---|
| **Spring Web** | 웹 MVC + 내장 톰캣 (`spring-boot-starter-web`) |
| **Lombok** | getter/setter 등 반복 코드 자동 생성 |

Spring Boot Version은 화면 기준 4.1.2. 검색창에 `web`을 치면 찾기 쉽습니다.

## 4. Lombok — 두 군데 다 연결해야 한다

Lombok은 `@Getter`, `@Setter`, `@Data`만 붙이면 getter/setter를 만들어 줍니다. 그런데 **두 곳**에 연결해야 동작합니다.

| 어디 | 왜 | 안 하면 |
|---|---|---|
| ① 프로젝트 (`pom.xml`) | 빌드(컴파일) 때 코드 생성 | 컴파일 에러 |
| ② STS (IDE) | 편집기가 생성된 메소드를 알게 | 실행은 되는데 편집기에 `getName()` 빨간 줄 |

### ② STS에 설치 (교안 1~6단계)

1. [projectlombok.org/download](https://projectlombok.org/download)에서 `lombok.jar` 받기 (예: `C:\dev\`)
2. 더블클릭, 안 되면 명령창에서 `java -jar lombok.jar`
3. 설치기에서 STS 위치 선택 (자동으로 안 잡히면 **Specify location...** → `SpringToolsForEclipse.exe`, STS 4는 `SpringToolSuite4.exe`)
4. **Install / Update** → "Install successful" → Quit
5. 확인: STS 폴더의 `.ini` 파일 `-vmargs` 아래에 `-javaagent:C:\sts-5.x\lombok.jar` 한 줄이 추가됨
6. STS **재시작** → `Help → About` 에 "Lombok v1.18.48 ... is installed"

### ① 프로젝트에 추가

Initializr에서 Lombok을 체크했으면 이미 들어 있습니다.

```xml
<dependency>
    <groupId>org.projectlombok</groupId>
    <artifactId>lombok</artifactId>
    <optional>true</optional>
</dependency>
```

부트가 아닌 일반 Maven 프로젝트(예: JSP/Tomcat 10)는 `<version>1.18.48</version>`과 `<scope>provided</scope>`를 직접 씁니다. 수정 후 **Maven → Update Project (Alt+F5)**.

### 확인

```java
import lombok.Getter;
import lombok.Setter;

@Getter @Setter
public class Member {
    private String name;
    private int age;
}
```

Outline 창에 `getName()`, `setName(String)`, `getAge()`, `setAge(int)`가 보이면 성공. myJSP에서 Bean마다 손으로 쓰던 getter/setter가 사라집니다.

## 5. 문제 해결 (교안 05)

| 증상 | 원인 · 해결 |
|---|---|
| 설치기에 STS가 안 보임 | Specify location으로 직접 지정 |
| 더블클릭해도 반응 없음 | `java -jar lombok.jar` (jar 연결 프로그램 문제) |
| About에 Lombok 없음 | STS 완전히 껐다 켜기, `.ini`에 javaagent 줄 확인 |
| 편집기에서 `getName()` 빨간 줄 | ② 미설치 또는 재시작 안 함 → Project Clean |
| 컴파일 에러 | ① pom.xml 의존성 누락 → Maven Update Project |
| `.ini` 저장이 안 됨 | STS를 `C:\Program Files\`에 두면 권한 문제 → `C:\sts-5.x\` 같은 곳에 |
| STS 5에서 Lombok 1.18.46 이하 안 됨 | 1.18.48 이상 사용 |
