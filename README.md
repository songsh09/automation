# automation

저장소 관리와 배포를 대신 해 주는 GitHub Actions 모음 (저장소 만들기·이름·설정 바꾸기, 커밋 기록 합치기, 유저스크립트 Gist 배포, Cloudflare Pages 지우기). 예전 이름은 repo-maker.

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

## 커밋 기록 합치기

같은 날(한국 시간), 같은 최상위 폴더를 고친 연속된 커밋을 하나로 묶음. 파일 내용은 그대로임.

1. 미리보기: `squash/저장소이름-날짜.json` (파일 이름은 겹치지만 않으면 됨)

   ```json
   {"repo": "games", "recent": 30}
   ```

2. Actions 실행 요약을 보고, 괜찮으면 거기 나온 커밋 주소를 `apply`에 넣어 새 파일로 올림

   ```json
   {"repo": "games", "recent": 30, "apply": "커밋 주소 40자리"}
   ```

| 항목 | 값 |
|---|---|
| `recent` | 최근 몇 개만 (없으면 전부) |
| `before` | 이 날짜 전 커밋만, 예: `"2026-12-01"` |
| `branch` | 브랜치 (없으면 기본 브랜치) |

- 이 저장소가 공개라 실행 기록도 공개됨 → 비공개 저장소는 커밋 제목·폴더를 가리고 날짜·개수만 보여 줌. 제목까지 보려면 저장소를 받아 `python3 scripts/squash_history.py`를 그 안에서 실행 (Claude에게 요청해도 됨)
- 적용 전에 원래 기록을 `backup/before-squash-날짜-시각` 브랜치로 남김
- 미리보기 뒤에 새 커밋이 생겼거나 정리 전후 파일이 다르면 멈춤
- 합친 뒤로는 커밋 주소가 바뀜 → 다른 곳에 받아 둔 저장소는 새로 받아야 함
- 병합 커밋은 한 줄 기록으로 펴짐
- Actions 탭 → 커밋 기록 합치기 → Run workflow로도 가능

## 유저스크립트 Gist 배포

userscripts 저장소(비공개)의 스크립트를 비밀 Gist로 복사함. 공개 저장소에서 돌아 Actions 무료 사용량을 안 씀.

1. userscripts의 main에 스크립트를 올림
2. 이 저장소의 `gist-sync/request` 내용을 바꿔 올리거나(현재 시각 한 줄이면 됨), Actions 탭 → 유저스크립트 Gist 배포 → Run workflow

- Gist와 내용이 같은 스크립트는 건너뜀
- 내용은 바뀌었는데 `@version`이 그대로면 마지막 자리를 올려 userscripts에 커밋한 뒤 복사
- 폴더에 `gist-id`가 없는 새 스크립트는 비밀 Gist를 만들고 업데이트 주소를 넣음
- 이 저장소의 실행 기록은 공개됨 → 스크립트 이름·Gist 주소는 출력하지 않고 번호와 버전만 보여 줌

## 직접 실행

Actions 탭 → Manage repository → Run workflow (만들기·이름 바꾸기만). 이름 바꾸기면 `rename_from`에 지금 이름을 넣음.

## 필요한 것

Actions Secrets의 `REPO_CREATOR_TOKEN` (classic PAT, `repo` 권한)

Gist 배포에는 `GIST_TOKEN` (Gists 읽기·쓰기 권한 토큰)도 필요함


## Cloudflare Pages 프로젝트 지우기
배포 기록이 100개가 넘어 Cloudflare 대시보드에서 못 지우는 Pages 프로젝트를 지움: Actions → "Cloudflare Pages 프로젝트 지우기" → Run workflow (프로젝트 이름 두 번).
필요한 비밀 값(Settings → Secrets and variables → Actions): `CLOUDFLARE_API_TOKEN`(권한: 계정 → Cloudflare Pages → 편집), `CLOUDFLARE_ACCOUNT_ID`. 쓸 때만 넣고 다 쓰면 지우기.
