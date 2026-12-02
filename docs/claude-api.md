# Claude 연동 (Make HTTP 모듈)

Claude API는 Make의 **HTTP › Make a Request** 모듈 하나로 호출한다.

## 모듈 설정

| 항목 | 값 |
|---|---|
| URL | `https://api.anthropic.com/v1/messages` |
| Method | `POST` |
| Headers | `x-api-key: <API 키>` · `anthropic-version: 2026-10-21` · `anthropic-beta: server-side-fallback-2026-07-01` · `content-type: application/json` |
| Body type | Raw · JSON |
| Parse response | Yes |
| Timeout | 300초, 실패 시 1회 재시도 |

> `anthropic-beta: server-side-fallback-2026-07-01` + 본문의 `"fallbacks": "default"`는 Claude가 요청을 거절(`stop_reason: "refusal"`)했을 때 API가 대체 모델로 같은 요청을 자동 재시도하게 한다.

## 요청 본문 (시나리오 A · 5번)

```json
{
  "model": "claude-opus-5-5",
  "max_tokens": 16000,
  "fallbacks": "default",
  "output_config": {
    "effort": "medium",
    "format": {
      "type": "json_schema",
      "schema": "<prompts/note-schema.json 내용>"
    }
  },
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "document",
          "source": {
            "type": "base64",
            "media_type": "application/pdf",
            "data": "{{toString(4.data; \"base64\")}}"
          }
        },
        {
          "type": "text",
          "text": "<prompts/note-generation.md 프롬프트 + 범위 · 이전 개념 목록>"
        }
      ]
    }
  ]
}
```

- `thinking`은 생략한다. Opus 5.5는 항상 adaptive thinking으로 동작하며 깊이는 `effort`로 조절한다 (기본 `medium`)
- PDF는 프롬프트 텍스트보다 **앞에** 둔다
- 시험할 때는 짧은 PDF를 써서 토큰 · operations 사용량을 줄인다

## 응답 처리

응답 `content` 앞쪽에는 `thinking` 블록이 올 수 있으므로 텍스트 블록만 꺼낸다.

```
{{last(map(5.data.content; "text"; "type"; "text"))}}
```

이 문자열을 6번 **JSON › Parse JSON**에 넣으면 `summary` · `key_concepts` · `prerequisites` · `review_questions` 필드로 나뉘고, 7번 Notion 항목에 매핑한다.

## 확인할 것

- [ ] `toString(4.data; "base64")`가 Make에서 실제로 base64 문자열을 만드는지 (History에서 입력값 확인)
- [ ] `stop_reason`이 `end_turn`인지 확인. `max_tokens`면 출력이 잘린 것이므로 범위를 줄이거나 `max_tokens`를 늘린다
- [ ] `stop_reason`이 `refusal`이면 Error Handler로 보내 알림 메일
