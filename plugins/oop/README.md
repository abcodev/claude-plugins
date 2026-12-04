# oop

Java·Kotlin 코드를 객체지향 관점에서 쓰고 리뷰하게 하는 Claude Code 플러그인입니다.
특정 프레임워크나 저장소에 묶이지 않습니다.

## 설치

```bash
claude plugin marketplace add abcodev/claude-plugins
claude plugin install oop@abco-plugins
```

설치 후 Claude Code 세션을 새로 열면 적용됩니다.
[arch](../arch) 와 역할이 겹치므로 둘 중 하나만 켜는 것이 좋습니다.

## 구성

| 종류 | 이름 | 쓰는 법 |
|---|---|---|
| 스킬 | `principles` | Java·Kotlin 코드를 쓰거나 고칠 때 자동으로 적용됩니다. 직접 부르려면 `/oop:principles` |
| 에이전트 | `oop-designer` | 코드를 쓰기 전에 "oop-designer 로 설계해줘" 라고 요청합니다. 객체 배치·타입·경계와 만들지 않을 것을 정합니다 |
| 에이전트 | `oop-reviewer` | 코드를 쓴 뒤 "oop-reviewer 로 리뷰해줘" 라고 요청합니다. `파일:라인` 근거로 지적합니다 |

## 지키게 하는 것

- 상태를 가진 객체가 그 상태의 규칙을 갖습니다. 서비스는 조율만 합니다.
- 식별자·금액·상태를 값객체·enum·sealed 타입으로 표현합니다.
- 해결할 문제가 없으면 패턴·인터페이스·계층을 만들지 않습니다.
- 기존 코드는 그대로 두고 새 코드에만 적용합니다.

주석 스타일은 다루지 않습니다. 저장소의 `CLAUDE.md` 나 `.claude/skills/` 에 규칙이 있으면 그쪽이 우선합니다.
