# claude-plugins

Java·Kotlin 백엔드 개발용 Claude Code 플러그인 모음입니다.
AI 가 코드를 쓸 때 객체지향·클린 아키텍처 원칙을 지키고, 필요 이상으로 만들지 않도록 잡아 줍니다.

## 플러그인

| 플러그인 | 하는 일 |
|---|---|
| [arch](plugins/arch) | 설계 → 구현 → 구조 리뷰 → 리팩터링까지 한 흐름으로 쓰는 명령 4개와 리뷰 에이전트 7개. 저장소별로 켜는 의존 규칙 검사 포함 |
| [oop](plugins/oop) | 코드를 쓸 때 자동으로 적용되는 객체지향 규칙과 설계·리뷰 에이전트 2개 |

처음이라면 **arch** 를 권합니다. 두 플러그인은 역할이 겹치므로 하나만 켜는 것이 좋습니다.

## 설치

필요한 것: [Claude Code](https://docs.claude.com/en/docs/claude-code), `git`, `python3`

```bash
claude plugin marketplace add abcodev/claude-plugins
claude plugin install arch@abco-plugins
```

설치 후 Claude Code 세션을 새로 열면 적용됩니다.

## 빠른 시작 (arch)

```
/arch:design   주문에 쿠폰 적용 기능 추가
```

설계안(어느 객체가 어떤 규칙을 갖는지, 무엇을 만들지 않는지)이 나옵니다. 확인 후 이어서:

```
/arch:implement
/arch:inspect
```

자세한 사용법은 [arch 문서](plugins/arch/README.md)를 보세요.

## 업데이트

```bash
claude plugin marketplace update abco-plugins
claude plugin update arch@abco-plugins
```

## 끄기·삭제

```bash
claude plugin disable arch@abco-plugins     # 끄기
claude plugin uninstall arch@abco-plugins   # 삭제
claude plugin marketplace remove abco-plugins
```
