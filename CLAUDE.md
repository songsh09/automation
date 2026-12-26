# automation — 작업 안내

사용자와는 **한국어**로 대화한다. 저장소 관리·배포용 GitHub Actions 모음이다. 요청 파일 형식·사용법·비밀 값은 [README.md](README.md).

## 꼭 지킬 것
- **공개 저장소다.** 파일·커밋 메시지·실행 기록에 비공개 저장소의 코드·바뀐 내용, Gist 주소, 토큰 값을 적지 않는다. 파일을 지워도 커밋 기록에는 남는다.
- 비공개 저장소의 이름·설명을 요청 파일에 적어야 하면, 공개된다는 것을 사용자에게 먼저 알린다.
- 비밀 값 등록은 사용자가 직접 한다. 값을 채팅으로 받지 않는다.
- 워크플로를 고치면 출력에 비공개 정보가 섞이지 않는지 확인하고, 사용법이 바뀌면 README.md도 같이 고친다.

## 요청 처리 순서
1. `git pull`로 최신 내용을 받는다.
2. `requests/`나 `squash/`에 **새 파일**을 만들어 `main`에 올린다. 이미 있는 파일을 고치면 처리되지 않는다. Gist 배포는 `gist-sync/request`를 현재 시각으로 바꾼다.
3. 실행이 성공했는지 확인한다: `gh run list -R songsh09/automation -L 3`, 자세히는 `gh run view 실행번호 -R songsh09/automation --log`. 안 되면 Actions 탭에서 본다.
4. 성공하면 처리한 요청 파일을 지워서 따로 올린다. 추가와 삭제를 한 번에 push하면 처리되지 않는다.

- `requests/`는 `main`이 아닌 브랜치에 올려도 바로 실행된다. 시험 삼아 올리지 않는다.
- 커밋 합치기는 미리보기 결과를 사용자에게 보여 주고 승인을 받은 뒤에 적용한다.

## 고친 뒤 검사
- 스크립트: `bash -n scripts/sync_gists.sh` · `python3 -m py_compile scripts/squash_history.py`
- 커밋 작성자는 `Claude <noreply@anthropic.com>`. 문서만 고친 커밋은 `문서: 바뀐 내용`.
