# Spring / Spring Boot 공부노트 — 목차

`C:\springboot`(STS workspace)와 `C:\pycharm`에 섞여 있던 스프링 수업 자료(2026-11-09~)를 정리했습니다.
노트 형식은 [myJSP](../myJSP/README.md) · [myPython](../myPython/README.md)과 같습니다.

> 이 PC에는 아직 실제 스프링 부트 프로젝트(`boot01` 등, `pom.xml`)가 없습니다. 프로젝트를 만들면 `mySpring/boot01/`처럼 추가하세요.

---

## 파일 목록

### 2026-11-09 (스프링 시작 — 역사 · 개발환경 · EL/JSTL)

| 파일 | 내용 | 자료 |
|---|---|---|
| [00_STS설치와_프로젝트생성.md](./공부노트/00_STS설치와_프로젝트생성.md) | workspace, Spring Starter Project 설정값(Maven · War · Java 17), 스타터 선택, Lombok 두 군데 연결과 문제 해결 | [sts_설치화면](./sts_설치화면/) · `Lombok_STS_연결_가이드.pdf` |
| [01_EJB에서_스프링부트까지.md](./공부노트/01_EJB에서_스프링부트까지.md) | EJB → 스프링(IoC/DI · AOP · PSA) → 부트(자동 설정 · 스타터 · 내장 톰캣), javax → jakarta, 연표·비교표 | `EJB_스프링_스프링부트_역사_교안_v2.pdf` |
| [02_EL과JSTL.md](./공부노트/02_EL과JSTL.md) | `${}` 표현식·연산자, `c:` `fmt:` `fn:` 태그, properties 다국어, javax/jakarta JSTL jar·URI 차이 | [el_jstl](./el_jstl/) |

---

## 큰 그림

```
myJSP (JSP · 서블릿 · JDBC · 직접 만든 DAO)
   │   손으로 하던 것: new 로 객체 생성, web.xml, 커넥션 풀, commit/rollback, getter/setter
   ▼
EL · JSTL          ← 화면에서 자바 코드 걷어내기          (02)
   ▼
Spring             ← 객체 생성·연결(DI), 트랜잭션(AOP)를 프레임워크가   (01)
   ▼
Spring Boot        ← 설정·서버까지 자동, Lombok으로 Bean 코드도 자동     (00, 01)
```

## 폴더 구조

```
mySpring/
├── el_jstl/        EL/JSTL 실습 (html 폼 4, jsp 3, properties 3)
├── sts_설치화면/    STS workspace · 새 프로젝트 · 의존성 선택 캡처 4장
└── 공부노트/
```

옮기지 않은 것: 교안 PDF 2개, JSTL jar 4개(`*.jar`는 `.gitignore` 대상), 빨간 표시 없는 중복 캡처 1장.
