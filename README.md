# songtag-config

SongTag 앱의 **원격 설정** 저장소. 앱은 실행 시 두 파일을 읽는다.

- `version.json`(iOS) · `version-android.json`(Android): 서비스 종료 / 강제 업데이트 / 업데이트 권고 / 공지. 스키마는 같고, Android 는 `storeURL` 에 Play 스토어 링크, 버전은 `versionName` 과 비교
- `korean-aliases.json`: 한글 검색 사전 (한글 별칭 → iTunes 원제). 앱 업데이트 없이 한글 검색어를 늘린다
- `catalog.json`: Mrs. GREEN APPLE 곡 목록(jams-map DB 사본) + 아티스트 한글 별칭
  - `songs`는 GitHub Actions(`sync-catalog`)가 매주 월요일 UTC 19:00에 jams-map DB에서 받아 덮어쓴다. 직접 고치지 않는다
  - `artists`(아티스트 한글 별칭)는 jams-map에 없어 이 파일에서 직접 고친다. 동기화는 건드리지 않는다
  - 앱이 jams-map 서버 대신 이 사본을 읽어, jams-map이 다운되거나 전송량이 늘어도 서로 영향을 주지 않는다
  - 수동 갱신: Actions 탭 → sync catalog → Run workflow. 비밀값 `SUPABASE_URL`·`SUPABASE_ANON_KEY` 필요

- 앱이 읽는 주소(raw): `https://raw.githubusercontent.com/eunjin3786/songtag-config/main/version.json`
- 파일은 반드시 **하나의 유효한 JSON 객체**. 모든 필드 optional.
- raw CDN 캐시로 수정 후 반영까지 **최대 ~5분 지연** 가능(앱은 로컬 캐시 무시).
- 문구(title/message/label)는 넣은 문자열이 **그대로** 표시됨(앱이 번역/가공 안 함). 원하는 언어로 직접 작성.
- 이 레포는 **public**이어야 한다 — raw.githubusercontent.com은 인증 없이 읽으므로, private면 앱이 아무 설정도 못 받아온다.

## 우선순위

동시에 여러 개 있으면 **blocked > minimumVersion(강제 업데이트) > recommendedVersion(업데이트 권고) > notice** 중 하나만 표시.

## 스키마

| 필드 | 타입 | 설명 |
|---|---|---|
| `blocked` | object? | 서비스 종료/차단. 전 버전 대상, **닫기 불가**, 업데이트 버튼 없음 |
| `blocked.title` | string? | 제목 (생략 시 앱 기본 "서비스 종료 안내") |
| `blocked.message` | string | 본문 (필수) |
| `blocked.linkURL` | string? | 안내 페이지 링크. 있으면 버튼 표시, 없으면 버튼 없이 완전 차단 |
| `blocked.linkLabel` | string? | 링크 버튼 라벨 (생략 시 "자세히 보기") |
| `minimumVersion` | string? | 이 버전 **미만**이면 강제 업데이트. 세그먼트 비교(`1.2 < 1.10`). 앱 버전은 `CFBundleShortVersionString` |
| `storeURL` | string? | App Store 링크. 강제 업데이트 "업데이트" 버튼이 여는 주소 |
| `updateMessage` | string? | 강제 업데이트 안내 문구 (생략 시 앱 기본 문구) |
| `recommendedVersion` | string? | 이 버전 **미만**이면 업데이트 권고 알림. "나중에"로 닫을 수 있고, 닫은 버전은 다시 안 뜸(버전을 올리면 다시 뜸) |
| `recommendMessage` | string? | 업데이트 권고 문구 (생략 시 앱 기본 문구). "업데이트" 버튼은 `storeURL`이 있을 때만 보임 |
| `notice` | object? | 전면 공지 (**닫기 가능**) |
| `notice.id` | string | 공지 식별자. 사용자가 "확인" 누르면 그 id는 다시 안 뜸. **새 공지는 id를 바꿔야 다시 뜬다** |
| `notice.title` | string? | 제목 |
| `notice.message` | string | 본문 (필수) |
| `showsRedeemCode` | bool? | PRO 결제 시트의 "코드 사용" 버튼 노출. `false`면 숨김, 생략하거나 설정을 못 받으면 보임 |

## 예시

아무것도 안 띄우기(기본):
```json
{ "minimumVersion": "0.0.0" }
```

서비스 종료(차단):
```json
{ "blocked": { "title": "서비스 종료 안내", "message": "이 앱은 더 이상 지원되지 않습니다.", "linkURL": "https://...", "linkLabel": "자세히 보기" } }
```

강제 업데이트:
```json
{ "minimumVersion": "2.0.0", "storeURL": "https://apps.apple.com/app/idXXXXXXXXX", "updateMessage": "업데이트가 필요해요" }
```

업데이트 권고:
```json
{ "recommendedVersion": "1.1.0", "storeURL": "https://apps.apple.com/app/idXXXXXXXXX", "recommendMessage": "새 기능이 추가됐어요" }
```

공지 팝업:
```json
{ "notice": { "id": "2026-07-2", "title": "공지", "message": "안내 문구" } }
```

## 앱 구현 위치(참고)

- 모델: `SongTag/Core/Models/AppUpdateConfig.swift`
- 체커: `SongTag/Core/Services/AppUpdateChecker.swift` (`configURL`이 이 파일의 raw 주소)
- 화면: `SongTag/UI/Components/AppUpdateGate.swift` — `.appUpdateGate()`를 루트 뷰에 적용

## korean-aliases.json

앱에 든 `SongTag/Resources/KoreanAliases.json`과 같은 형식. 앱은 실행할 때 받아 기기에 저장하고, 받지 못하면 저장된 것 → 앱에 든 것 순으로 쓴다.
JSON이 깨졌거나 `songs`가 비어 있으면 앱이 무시하므로, 실수로 올려도 검색이 망가지지 않는다.

- `artists[]`: `id`(iTunes artistId), `name`, `aliases`(띄어쓰기 없이 소문자로 비교)
- `songs[]`: `ko`(한글 표기), `title`(iTunes 원제), `artist`(iTunes 아티스트 이름)

고친 뒤에는 앱의 `KoreanAliases.json`에도 같은 내용을 넣어 두면, 처음 설치한 사용자도 오프라인에서 최신 사전을 쓴다.
