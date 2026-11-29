# repo-maker

`requests/`에 `.json` 파일을 새로 올리면 GitHub Actions가 저장소를 만들거나 이름을 바꿈. 휴대폰에서도 파일만 올리면 됨.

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

## 직접 실행

Actions 탭 → Create or rename repository → Run workflow. 이름 바꾸기면 `rename_from`에 지금 이름을 넣음.

## 필요한 것

Actions Secrets의 `REPO_CREATOR_TOKEN` (classic PAT, `repo` 권한)
