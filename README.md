# repo-maker

`requests/`에 `.json` 파일을 새로 올리면 GitHub Actions가 저장소를 만들거나, 이름·설정을 바꿈. 휴대폰에서도 파일만 올리면 됨.

## 새 저장소 만들기

`requests/저장소이름.json`

```json
{"name": "kart", "visibility": "private", "description": "카트 게임"}
```

- `visibility` 기본값은 `private`, 같은 이름 저장소가 있으면 건너뜀
- README가 들어간 채로 만들어짐

## 저장소 이름 바꾸기

`requests/rename-지금이름.json`

```json
{"rename": "YTtoolkit", "to": "userscripts"}
```

- 옛 주소로 들어가거나 push해도 GitHub이 새 주소로 넘겨 줌
- 바꿀 이름의 저장소가 이미 있으면 건너뜀

## 저장소 설정 바꾸기

`requests/edit-저장소이름-무엇.json` (파일 이름은 겹치지만 않으면 됨). `repo`에 필요한 항목만 넣음.

```json
{"repo": "kart", "visibility": "public", "description": "카트 게임", "topics": ["game", "web"], "pages": true}
```

| 항목 | 값 |
|---|---|
| `visibility` | `"public"` / `"private"` |
| `description` | 설명 한 줄 |
| `homepage` | 설명 옆에 보이는 링크 (게임 주소 등) |
| `default_branch` | 기본 브랜치 (이미 있는 브랜치여야 함) |
| `issues` / `wiki` / `projects` / `discussions` | `true` / `false` — 탭 켜기·끄기 (꺼도 내용은 남음) |
| `topics` | 토픽 목록 (소문자·숫자·하이픈으로 자동 변환) |
| `pages` | `true`(기본 브랜치 루트) / `{"branch": "main", "path": "/docs"}` / `false`(끄기) |
| `archive` | `true`(보관, 읽기 전용) / `false`(보관 풀기) |

- 보관된 저장소를 고치면 먼저 보관을 풀고, `archive: true`가 있으면 마지막에 다시 보관함
- 무료 계정은 비공개 저장소에 Pages를 못 씀 → `"visibility": "public"`과 같이 넣으면 됨
- 결과(Pages 주소 등)는 Actions 실행 화면의 요약에 나옴

## 직접 실행

Actions 탭 → Manage repository → Run workflow (만들기·이름 바꾸기만). 이름 바꾸기면 `rename_from`에 지금 이름을 넣음.

## 필요한 것

Actions Secrets의 `REPO_CREATOR_TOKEN` (classic PAT, `repo` 권한)


## Cloudflare Pages 프로젝트 지우기
배포 기록이 100개가 넘어 Cloudflare 대시보드에서 못 지우는 Pages 프로젝트를 지움: Actions → "Cloudflare Pages 프로젝트 지우기" → Run workflow (프로젝트 이름 두 번).
필요한 비밀 값(Settings → Secrets and variables → Actions): `CLOUDFLARE_API_TOKEN`(권한: 계정 → Cloudflare Pages → 편집), `CLOUDFLARE_ACCOUNT_ID`. 쓸 때만 넣고 다 쓰면 지우기.
