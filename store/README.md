# 스토어 글 (App Store, Google Play)

App Store Connect와 Google Play Console에 그대로 보일 글의 원본입니다. 스토어 실행(`.github/workflows/store-release.yml`)의 prepare가 이 파일들을 읽어 콘솔의 칸에 넣습니다. 설계는 `build/v191/notes/auto-deploy-design.md` 2-3절입니다(개발 PC에만 있음).

## 고칠 때의 규칙

- **글은 여기서만 고칩니다. 콘솔에서 고치지 않습니다.** 콘솔에서 고친 글은 다음 prepare가 이 파일의 글로 덮어씁니다. 고칠 것이 생기면(심사의 메타데이터 거절 포함) 이 폴더를 고쳐 커밋하고 prepare를 다시 돌립니다. prepare의 dry_run은 콘솔의 값과 이 폴더의 값이 다른 칸을 보여 줍니다. 예외는 하나입니다. 스토어 실행 없이 손으로 낼 때의 심사 메모는 이 폴더의 틀을 붙여 넣은 뒤 아래 "심사 메모"의 '손으로 낼 때만 쓰는 변형'대로 콘솔에서 바꿉니다. 변형 자체를 바꿀 일이 생기면 그것도 여기서 고칩니다.
- 모든 문장은 `version.txt`의 앱 버전 코드에서 사실이어야 합니다(클라이언트 패치 `client/patches`, 서버 `server/api`). 화면 이름은 앱의 글(한국어/영어 짝)과 같게 씁니다.
- 파일 하나가 칸 하나입니다. UTF-8(NFC), 끝에 줄바꿈 하나, 탭·CR·줄 끝 공백 없음. 칸의 값은 끝의 줄바꿈을 뺀 글입니다.
- 고친 뒤 검사를 돌립니다.

  ```sh
  python3 -I scripts/check-store-text.py
  python3 -I -B -m unittest discover -s scripts -p 'test_check_store_text.py'
  ```

- 앱 버전을 올리면 `appstore/version.txt`와 `play/version.txt`를 함께 올리고, 그 판의 바뀐 것에 맞게 `whats_new.txt`(두 언어)와 `release_notes.txt`를 **반드시** 다시 씁니다. 검사는 글이 어느 판의 것인지 모르므로, 다시 쓰지 않으면 앞 판의 변경이 그대로 나갑니다. 버전 파일을 올리는 커밋에 이 세 파일도 함께 넣습니다. 두 스토어의 버전이 갈라지면 검사에 `--allow-version-split`을 줍니다.

## App Store (`appstore/`)

| 파일 | App Store Connect의 칸 | 한도 |
|---|---|---|
| `version.txt` | 버전 번호(스토어 실행의 `version`과 같아야 함) | X.Y.Z |
| `distribution.txt` | 콘솔의 칸이 아닙니다. 심사 메모 검사(`unlisted`면 Apple이 요구하는 문장)와 submit의 안내에 씁니다. `unlisted`(등록되지 않은 앱) 또는 `public`. 콘솔의 배포 방법은 늘 '공개'로 두고, Unlisted는 요청이 승인되면 Apple이 바꿉니다([docs/store-release.md](../docs/store-release.md) A3) | — |
| `locales.txt` | 넣을 현지화의 App Store Connect 언어 코드, 한 줄에 하나. 첫 줄이 기본 언어 | — |
| `copyright.txt` | 버전 페이지의 저작권(언어 공통, 한 칸). ©는 Apple이 붙이므로 쓰지 않음 | `YYYY 이름` |
| `review_notes.txt` | 앱 심사 정보 → 메모(Notes), 영어 하나 | 채운 뒤 4000바이트 |
| `<언어>/name.txt` | 앱 정보 → 이름 | 2–30자 |
| `<언어>/subtitle.txt` | 앱 정보 → 부제목 | 30자 |
| `<언어>/promotional_text.txt` | 버전 페이지 → 프로모션 텍스트(새 제출 없이 바꿀 수 있음) | 170자 |
| `<언어>/description.txt` | 버전 페이지 → 설명(일반 텍스트) | 4000자 |
| `<언어>/keywords.txt` | 버전 페이지 → 키워드. 쉼표로 나누고 쉼표 옆에 공백 없음 | 100바이트 |
| `<언어>/whats_new.txt` | 버전 페이지 → 이 버전에서 업데이트된 사항 | 4000자 |
| `<언어>/support_url.txt` | 버전 페이지 → 지원 URL | https URL |
| `<언어>/marketing_url.txt` | 버전 페이지 → 마케팅 URL(선택, 빈 파일이면 비움) | https URL |
| `<언어>/privacy_url.txt` | 앱 정보 → 개인정보 처리방침 URL | https URL |

- **이름**: 한국어 이름은 `HJViewer: PC 원격 제어`, 영어 이름은 `HJViewer: Remote Desktop`입니다. 이름에는 학교 이름을 쓰지 않습니다. 연세대학교도 App Store의 개발자이고, 지침 4.1(c)는 다른 개발자의 이름을 그 개발자의 허락 없이 앱 이름에 쓰지 못하게 합니다. 2026-10-28에는 학교의 서면 허락서를 붙여 콘솔의 이름 `HJViewer: 연세행정 PC 원격 제어`를 그대로 쓰기로 했으나, 2026-10-29에 소유자가 허락서 없이 내기로 해 이 이름으로 돌아왔습니다([docs/store-release.md](../docs/store-release.md)의 B4). 콘솔의 이름은 2026-10-29의 1.9.2 손 제출 때 이 이름으로 바꿨습니다.
- **언어**: `ko`(기본)와 `en-GB`. 한국 App Store의 언어는 한국어와 English (U.K.)이므로 영어 글은 영국식 철자(colour, favourites, centred)로 씁니다. 영어 글에 한글은 팀 이름 `프로젝트TF` 하나만 씁니다.
- **첫 App Store 버전에는 What's New 칸이 없습니다.** 첫 버전에서는 `whats_new.txt`를 보내지 않습니다(스토어 실행이 App Store Connect의 버전 상태로 첫 버전인지 압니다). 파일은 다음 버전과 TestFlight 안내를 위해 그 판의 바뀐 것으로 둡니다. 첫 App Store 버전은 1.9.4로 나갔으므로(소유자가 손으로 제출, 2026-12-22에 출시를 확인. [docs/store-release.md](../docs/store-release.md)의 "첫 App Store 버전만"), 다음 App Store 버전(1.9.5로 낼 계획)부터는 이 파일의 글이 버전 페이지의 '이 버전에서 업데이트된 사항'에 나갑니다. 손으로 낼 때는 소유자가 이 파일의 글을 콘솔에 그대로 넣습니다.
- **지원 URL**은 처리방침의 10절(문의와 변경)로 바로 갑니다. 한국어 현지화는 한국어 절(`#10-문의와-변경`, 퍼센트 인코딩), 영어 현지화는 영어 절(`#10-contact-and-changes`)입니다. 심사 지침 1.5가 지원 URL에서 연락 방법을 쉽게 찾을 수 있어야 한다고 하고, 저장소 첫 화면에는 연락처가 없기 때문입니다.
- **iOS 글에는 Android, Google, Play를 쓰지 않습니다**(심사 지침 2.3.10). 심사 메모도 같습니다.
- 고객이 읽는 글(이름, 부제목, 프로모션 텍스트, 설명, 키워드, What's New)에는 베타·체험판·데모를 뜻하는 말과 가격을 쓰지 않습니다(지침 2.2, 2.3.7). iOS 글에는 Galaxy나 Samsung 같은 다른 기기 이름도 쓰지 않습니다.
- 이름, 부제목, 키워드, 프로모션 텍스트, What's New에는 다른 앱의 이름(RustDesk, TeamViewer, AnyDesk, Chrome Remote Desktop 등)을 쓰지 않습니다(지침 4.1의 메타데이터 도움말). 설명에도 쓰지 않습니다(소유자 결정, 2026-10-26, SUBMIT 0-2 #25). RustDesk를 바탕으로 했다는 것과 관련이 없다는 것은 심사 메모와 앱의 정보 화면에 남습니다. 검사의 `OTHER_APPS_IN`에 `description.txt`가 있습니다.
- `testflight/`는 외부 TestFlight를 켤 때만 둡니다(`what_to_test.ko.txt`, `beta_description.ko.txt`). 지금은 내부 테스트만 쓰므로 없습니다.

### 심사 메모 (`review_notes.txt`)

- 영어 메모의 틀이고, 데모 PC 한 대 판입니다. 자리 표시는 `{{DEMO_PC_ID}}`와 `{{DEMO_PC_PASSWORD}}` 둘뿐이고, 스토어 실행이 environment `store`의 시크릿 `REVIEW_DEMO_PC_ID`, `REVIEW_DEMO_PC_PASSWORD`로 실행 중에 채웁니다. 데모 PC 두 대, 시험한 기기, Windows 비밀번호는 손으로 낼 때의 변형입니다(아래). 1.9.2를 손으로 낼 때는 이 한 대 판의 영상 문단을 영상 없는 꼴(아래)로 바꾸고, 내는 때 데모 PC의 HJViewer가 아직 App Review 계정으로 로그인된 채이면 그 변형(아래, 고르는 법도 거기)을 쓰고(로그인이 끝났으면 이 틀의 로그아웃 문단 그대로), 시험한 기기를 밝히면 Tested on 문장을 더합니다(학교의 허락서와 영상은 첨부하지 않으므로 허락서 문장은 넣지 않음, 소유자 결정 2026-10-29). 데모 PC는 웹캠이 있고 Windows 사용자에 비밀번호가 없는 한 대입니다.
- **데모 계정 자체(ID와 비밀번호)는 메모에 쓰지 않습니다.** 앱 심사 정보 → 로그인 정보(Sign-In Information) 칸으로만 가고, 값은 시크릿에서 옵니다.
- **채운 메모는 로그에 찍지 않습니다.** 검사와 스토어 실행은 바이트 수만 찍고 해시도 찍지 않습니다. 틀이 공개돼 있으므로, 해시가 있으면 로그를 읽는 사람이 짧은 데모 PC 비밀번호를 맞혀 볼 수 있습니다. 데모 PC 비밀번호는 16–32자(ASCII)로 정합니다. 스토어 실행은 32바이트보다 긴 값을 거부합니다(`--filled`).
- 4000바이트는 글자가 아니라 바이트입니다. 검사는 데모 PC ID 16바이트, 비밀번호 32바이트(최악)로 채우고 줄바꿈을 CRLF(2바이트)로 셉니다.
- `distribution.txt`가 `unlisted`면 메모에 Apple이 요구하는 문장 `This app is intended for unlisted distribution.`이 한 문단으로 있어야 합니다(지금 첫 문단).
- 데모 계정 문단과 그다음 데모 PC 문단의 문장은 `docs/distribution.md` "iOS: 심사용 데모 계정" 3번이 인용합니다. 그 절과 함께 고칩니다.
- 영상 문단(`The screenshot of the My PCs list and the attached video show …`)은 App Store 제출에 교직원 기능(교직원 계정의 내 PC 목록과 지원 코드)의 영상을 첨부하고, 올린 스크린샷에 내 PC 목록이 있다는 전제입니다. 영상을 첨부하지 않으면 문단을 `The screenshot of the My PCs list shows what the demo account cannot: a staff account's PC list.`로 바꾸고(−41바이트), 올린 스크린샷에 내 PC 목록이 없으면 문단 첫머리를 `The attached video shows`로 바꿉니다. 둘 다 없는 제출(외부 TestFlight 등)에서는 문단을 뺍니다. 1.9.2의 손 제출은 영상을 첨부하지 않으므로(소유자 결정 2026-10-29) 영상 없는 꼴을 씁니다. 이 문단에는 비밀번호 없는 연결과 켜기를 넣지 않습니다. 비밀번호 없는 연결은 운영자가 켤 때만 되는 기능이라, 앱을 소개하는 문단처럼 그 조건을 붙여서만 씁니다.
- Apple의 승인 문단: `Apple approved unlisted app distribution for this app on November 11, 2026.` Apple이 2026-11-11에 등록되지 않은 앱 배포(Unlisted)를 승인했고, 그 뒤의 모든 제출에 필요한 사실이라 2026-12-23에 이 틀의 둘째 문단으로 넣었습니다(문단 구분까지 79바이트. 그 전에 손으로 낸 1.9.4의 메모에는 콘솔에서 넣었음). 손으로 낼 때는 제출하기 전에 콘솔의 메모에 이 문단이 있는지 봅니다.
- 조건이 맞을 때 이 파일을 고쳐 더하는 문장(스토어 실행으로 낼 때도 씀). 더해도 최악의 경우(ID 16, 비밀번호 32바이트, CRLF) 4000바이트 안이고(3928바이트), `scripts/test_check_store_text.py`의 `test_the_review_notes_room_for_every_conditional_sentence`가 그 합계를 고정합니다(문구를 바꾸면 그 시험도 바꿉니다):
  - 학교의 서면 허락서를 첨부할 때, 앱을 소개하는 문단(`HJViewer is a remote desktop app …`, 지금 셋째 문단) 끝에: `The university's written permission to use its name and its SSO login is attached.` 앞의 공백까지 83바이트입니다. 1.9.2는 허락서를 첨부하지 않으므로(소유자 결정 2026-10-29, [docs/store-release.md](../docs/store-release.md)의 B4) 이 문장을 넣지 않습니다. 손으로 낼 때는 이 파일을 고치지 않고, 아래 변형처럼 콘솔에 붙여 넣은 메모에 넣습니다.
- 손으로 낼 때만 쓰는 변형(2026-10-28, 1.9.2의 App Review 통과 계획. 개발 PC의 `build/appstore-listing/submit/PASS-PLAN-1.9.2.md`). 스토어 실행은 위의 자리 둘만 채우므로 이 변형으로는 낼 수 없습니다. 이 파일은 고치지 않고, 콘솔에 붙여 넣은 메모를 콘솔에서 바꾸며, `<…>`도 콘솔에서만 채웁니다. 아래의 문단 번호와 바이트 수는 승인 문단을 넣기 전의 틀(2026-10-29)로 센 것입니다. 지금 틀에서는 둘째 문단부터 한 칸씩 밀려 있고, 아래에서 '승인 문장을 더한' 꼴이 지금의 틀입니다(날짜가 가장 긴 날짜 `September 30, 2026`보다 한 글자 짧아 1바이트씩 적음). 바이트는 같은 셈의 최악값입니다:
  - 데모 PC가 두 대일 때(두 PC에 같은 영구 비밀번호): 다섯째 문단의 첫 문장을 `The demo account reaches only the demo Windows PCs, both with the password {{DEMO_PC_PASSWORD}}: ID {{DEMO_PC_ID}}, or ID <second PC ID> if the first is offline.`로, 같은 문단의 `stays empty, even for the demo PC.`를 `stays empty, even for the demo PCs.`로 바꾸고, 여섯째 문단의 `On the demo PC, please`를 `On a demo PC, please`로, 마지막 문단의 `type the demo PC's ID`를 `type a demo PC's ID`로 바꿉니다. 둘째 ID 16바이트로 +60바이트입니다. 1.9.2의 손 제출은 데모 PC 한 대로 내므로 이 변형을 쓰지 않습니다.
  - 제출 전에 시험한 기기와 OS를 밝힐 때: 셋째 문단 끝에 ` Tested on <devices and OS versions>.` 실제로 시험한 기기 모델과 OS만 쓰고, 앞의 공백과 마침표까지 80바이트 안으로 둡니다.
  - 데모 PC의 Windows 사용자에게 비밀번호가 있을 때: 여섯째 문단의 `Its Windows user has no password; on the lock screen, click Sign in.`을 `On the lock screen, choose "OS password" in the session's menu and enter <Windows password>.`로 바꿉니다. 비밀번호 32바이트로 +38바이트입니다.
  - 데모 PC에 웹캠이 없을 때: 열째 문단의 `which we do not give out).`를 `which we do not give out; the demo PC has no camera).`로 바꿉니다(+27바이트). 두 대면 `which we do not give out; the demo PCs have no camera).`입니다(+29바이트).
  - 영상을 첨부하지 않을 때: 위 영상 문단의 바꿈(−41바이트).
  - 데모 PC의 HJViewer가 App Review 계정으로 로그인된 채일 때(2026-10-29의 1.9.2 손 제출. 소유자가 확인 로그인과 [계정 삭제]를 건너뛰어 그 상태로 냄, [docs/server-runbook.md](../docs/server-runbook.md) 7-17의 기록): 여섯째 문단의 `On the demo PC, please leave HJViewer signed out: signing in and out there takes the PC offline.`을 `On the demo PC, HJViewer is signed in to the demo account; do not sign out there, as that takes the PC offline. If it says its login ended (as deleting the account does), click Close and leave it signed out; the PC stays online.`로 바꾸고(+132바이트), 다섯째 문단의 기기 알림 문장이 데모 PC의 HJViewer도 말하도록 `If the app says "A new device logged in"`을 `If the app or HJViewer on the demo PC says "A new device logged in"`으로 바꿉니다(+27바이트). 심사자가 계정을 지우면 데모 PC의 HJViewer가 "이 기기의 로그인이 끝났습니다" 창을 띄우므로 Close로 닫게 하는 문장이고, 그래도 데모 PC는 묶음으로 온라인에 남습니다(1.9.2의 hjv-api). 데모 PC 두 대 변형과 함께 쓰는 꼴은 세지 않았으므로, 그때는 다시 셉니다. **이 변형은 내는 때의 데모 PC 상태로 고릅니다.** 2026-10-29 13:18(KST)의 제출 뒤 심사자가 앱에서 계정을 지웠으면 데모 PC의 로그인은 끝났고, 그때 이 변형의 첫 문장(`HJViewer is signed in to the demo account`)은 거짓입니다. 내기 전에 사용자가 데모 PC의 HJViewer에서 설정 → 계정을 새로 열어 봅니다(로그인이 끝났으면 "이 기기의 로그인이 끝났습니다" 창이 뜸: [닫기]로 닫고 [로그인]은 누르지 않음, docs/server-runbook.md 7-17의 4번). 저널이 남아 있는 동안(30일)은 운영 에이전트가 7-17 5번 블록의 `J=` 줄을 `--since yesterday` 대신 `--since '2026-10-29 13:18'`로 돌려 넷째 줄(`account: deleted at its own request (acct=$T`)로 그 뒤의 [계정 삭제] 수도 셉니다. 계정 탭에 로그인이 있고 그 수가 0일 때만 이 변형을 쓰고, 아니면 이 틀의 로그아웃 문단과 기기 알림 문장을 그대로 둡니다. 2026-11-11에 낼 판을 1.9.3(빌드 263142133)으로 바꿨고 콘솔의 메모는 이 변형 그대로이므로, 다시 낼 때 이 확인을 다시 합니다. 그 뒤 실제로 낸 것은 1.9.4(빌드 263160029)이고 App Store에 출시되었습니다(소유자가 손으로 제출. 그때 콘솔의 메모가 어느 꼴이었는지는 여기 적혀 있지 않음). 다음에 손으로 낼 때도 내는 때의 데모 PC 상태로 이 변형을 고릅니다.
  - 이 변형을 위의 두 문장과 함께 넣으면 4000바이트를 넘을 수 있습니다. 넘으면 Tested on 문장을 뺍니다. 시험은 1.9.2를 실제로 낸 꼴(2026-10-29, 한 대 판에 영상 없는 꼴, 로그인된 채의 데모 PC, 기기 시험을 하지 않아 Tested on 없이: 3884바이트. Tested on을 더하면 3964바이트, 승인 문장을 더하면 Tested on 없이 3964바이트, 둘 다면 4044바이트라 Tested on을 뺌), 데모 PC를 로그아웃해 둔 꼴(영상 없는 꼴과 Tested on, 3805바이트. 승인 문장까지 3885바이트)과, 두 대에 허락서·승인 문장을 넣고 Tested on을 뺀 꼴(3989바이트)을 셉니다. 한 대 판에 허락서·승인 문장과 Tested on을 함께 넣으면 4009바이트라 Tested on을 뺍니다(3929바이트). 한 대 판은 Tested on을 빼면 웹캠 없음과 Windows 비밀번호를 함께 넣어도 4000바이트 안입니다(허락서·승인 문장까지 3994바이트). 두 대에 웹캠 없음이나 Windows 비밀번호를 허락서·승인 문장과 함께 넣으면 Tested on을 빼도 4018·4027바이트이므로, 그때는 문장을 더 줄여 다시 셉니다. 승인 문단이 틀에 든 지금(2026-12-23) 시험이 세는 것은 한 대 판에 영상 없는 꼴과 Tested on(3884바이트), 로그인된 채의 데모 PC 변형(Tested on 없이 3963바이트, 더하면 4043바이트라 뺌), 두 대에 허락서를 넣고 Tested on을 뺀 꼴(3988바이트)입니다.
- 2026-10-28에 1.9.2의 App Review 통과 계획에 맞춰 고쳤습니다. iOS 앱은 세션을 녹화하지 않으므로 녹화 문장을 뺐고, 앱 잠금은 Face ID와 Touch ID로, 계정 삭제는 iPhone·iPad 앱에서로 밝혔으며, 한국어 로그인 실패 문구, 데모 PC 문단(1.9.2의 hjv-api에서 데모 PC는 App Review 계정에 묶이고 그 HJViewer는 로그아웃된 채로 둠), 터미널의 "Run as administrator" 항목, 카메라·터미널을 PC 주인이 끌 수 있다는 것을 더했습니다. 지침 4.8 문구는 이제 로그인을 말하는 문단(`This server is for …`)에 늘 있습니다. 수출 규정 문단과 iOS 13.0 문장(Info.plist와 메타데이터가 답함), Local network 문단(권한 창의 문구가 같은 것을 말함)은 위 두 문장을 함께 넣은 최악의 경우를 4000바이트 안에 두려고 뺐습니다. 앱을 소개하는 문단 끝의 `and works the same in every region`도 통과 계획의 상자처럼 뺐습니다. 국가나 넓은 대역 단위의 차단이 없는지 아직 확인하지 못한 주장이기 때문입니다(통과 계획 부록 B 6번). 확인한 뒤 다시 넣으면 그 문단의 마지막 문장이 `It costs nothing, has no ads or in-app purchases, and works the same in every region.`이 되고(+33바이트), 손으로 낼 때의 꼴도 이 틀에서 만들므로 함께 바뀝니다(위의 바이트를 다시 셈).
- 2026-10-29에 데모 계정 문단의 `its "My PCs" tab stays empty`에 `, even for the demo PC`를 더했습니다(+22바이트). 빈 내 PC 목록의 앱 안내("You have no PCs here yet. Install HJViewer on a PC and log in there with the same Yonsei portal account: the PC then shows up here.")는 데모 PC에서 로그인하라고 이끄는데, 데모 PC는 이 계정에 묶여 있어도 목록에 보이지 않고, 거기서 로그인했다 로그아웃하면 오프라인이 되기 때문입니다. 그래서 한 대 판에 허락서·승인 문장과 Tested on을 함께 넣으면 Tested on을 뺍니다(위).

## Google Play (`play/`)

| 파일 | Play Console의 칸 | 한도 |
|---|---|---|
| `version.txt` | 출시 이름의 버전(스토어 실행의 `version`과 같아야 함). iOS와 버전이 갈라질 수 있어 따로 둠 | X.Y.Z |
| `ko-KR/release_notes.txt` | 출시 노트(ko-KR). 프로덕션에 손으로 낼 때와 스토어 실행이 비공개 테스트 트랙 `alpha`에 올릴 때 같은 글을 씀 | 아래 두 줄을 더해 500자 |

- **출시 노트는 스토어에서 모두가 읽습니다.** Google Play에 나가 있는 버전에서 바뀐 것을 씁니다. 그 사이에 Play에 올리지 않고 지나간 버전이 있으면 그 버전의 변경도 넣고, 이미 나간 버전에 있던 것은 뺍니다.
- 노트 끝에 두 줄을 더합니다. 스토어 실행은 스스로 더하고, 프로덕션에 손으로 낼 때는 손으로 넣습니다([docs/store-release.md](../docs/store-release.md)의 "Google Play 프로덕션 출시"): `HJViewer <버전> (<versionCode>)`와 `소스 코드(AGPL-3.0): https://github.com/<저장소>/tree/<커밋>`. Play 빌드에는 고지 파일이 없으므로 앱을 받은 사람이 그 빌드의 소스를 찾게 하는 줄입니다(AGPL). 검사는 versionCode 10자리, 커밋 40자, 저장소는 둘 가운데 긴 비공개 빌드 저장소의 이름으로 세어 합이 500자 안인지 봅니다.
- Play 글에는 iPhone, iPad, iOS, App Store, TestFlight를 쓰지 않습니다.
- Play 등록정보(제목, 간단한 설명, 자세한 설명)와 그래픽은 자동화하지 않으므로 여기 없습니다. 손으로 넣습니다.

## 모든 글에 쓰지 않는 것

- 시범 안내와 체험판·시험판·'정식 서비스가 아닙니다' 같은 말. 1.9.1부터 정식 서비스입니다.
- `rustdesk://` 링크(1.9.1의 휴대폰은 `hjviewer://`만 엶), QR 화면(1.9.1에 없음).
- 채울 자리 `<…>`, TODO 같은 표시, 이메일 주소, IP 주소.

## 절대 넣지 않는 것

이 저장소는 공개입니다. 아래 값은 비공개 저장소의 시크릿(environment `store`)에서 스토어 실행이 채우거나, 소유자가 콘솔에 직접 넣습니다.

- 데모 계정의 ID와 비밀번호(App Store의 로그인 정보 칸, Play의 앱 액세스)
- 데모 PC의 ID와 비밀번호(메모의 자리 표시로만)
- 심사 연락처의 이름과 전화번호
- 테스터 이메일 목록, API 키, Issuer ID, Key ID
- 운영 서버의 주소, 실제 사람의 이름과 포탈 ID, 실제 PC의 ID
- 학교 공문, App Privacy 판단 메모, 제출 분석(`build/appstore-listing/submit`)
- 이미지(스크린샷, 아이콘, 그래픽). `build/` 밑에 두고 손으로 올립니다.

`scripts/ci.sh leak`은 이 폴더도 봅니다.

## 이 글이 기대는 사실 (1.9.1, 1.9.2, 1.9.3, 1.9.4, 1.9.5)

- 앱 안의 계정 삭제: 설정 → 계정 → [계정 삭제](영어 화면 "Delete account"). 확인 창에 '삭제'('delete')를 넣으면 바로 지우고 "계정을 삭제했습니다" 창을 띄웁니다. 내 PC 목록의 PC가 계정에서 빠지고, 모든 기기가 로그아웃되며, 기기 목록·중계 장치 승인·켜기 요청 기록이 지워집니다. 다시 로그인하면 빈 계정으로 시작합니다. 다만 계정을 지우면 명단(allowlist) 항목도 지워지므로, 운영자가 명단에 있는 ID만 받는 동안에는 운영자가 다시 넣어야 로그인됩니다(App Review 계정은 항목이 남음. 클라이언트 0154·0155·0160, hjv-api `POST /api/hjv/account/delete`, `docs/privacy.md` 8절).
- 설정: 휴대폰의 '고급' 머리가 '고급 설정'(Advanced settings)이고, Android의 하드웨어 코덱과 녹화가 그 아래로 옮겨짐. 계정, 보안(앱 잠금), 설정, 정보는 그대로(0149·0150).
- 시범 안내 없음(0153). App Store 설치본은 업데이트 화면의 [App Store 열기]로 App Store에서 업데이트(0156).
- 휴대폰은 `hjviewer://`만 받고, QR 화면과 카메라·사진 권한이 없음. 원격 PC의 카메라 보기는 그대로(0157·0159).
- 정보 화면의 '개인정보 처리방침'과 소스 코드 링크는 앱 밖의 브라우저에서 열림. 터미널 메뉴에 베타 표시 없음(0158).
- iOS 13.0 이상, iPhone과 iPad.
- 1.9.2: '로그인이 풀렸습니다'(영어 화면 "You were logged out") 안내가 "보안 키는 로그인한 기기에만 남고, 백업이나 복원으로도 다른 기기로 옮겨지지 않습니다."라고 알림(0163). 고정 서버 빌드는 RustDesk의 페이지로 가는 단추를 보이지 않음: 연결한 PC가 보낸 안내나 그 PC에 관한 안내 창의 링크 단추(rustdesk.com의 도움말), Wayland 키보드 안내의 'Why this happens', Windows 상태 줄의 setup_server_tip(0164, 0167). iOS의 최소 판은 13.0 그대로(1.9.2에서 15.0으로 올리지 않음).
- 1.9.3: 'OS 비밀번호' 창의 '자동 로그인'(영어 화면 "OS Password", "Auto Login")은 1.9.3 이상의 PC에는 그 PC가 로그인 화면이나 잠금 화면일 때만 Windows 비밀번호를 넣음(1.9.2의 PC에는 전처럼, 클라이언트 0173). 파일 받기는 PC가 보낸 파일 이름과 폴더를 받는 기기에서 확인해 받는 폴더 밖에 쓰지 않고, 덮어쓰기를 묻지 않고 있던 파일을 바꾸지 않음(거절되면 Windows 앱은 작업에 "오류 · <이유>", 휴대폰은 작업 창에 "오류!"와 그 아래 이유). 받다가 끊긴 파일을 다시 받으면 "받다 만 파일이 있습니다. 처음부터 다시 받을까요?"(영어 화면 "A download of this file was cut off. Start it over?")와 [처음부터 받기](0175, 0182). Windows에서 받을 때는 장치 이름(CON, NUL, COM1 등)의 파일을 받지 않음(0181). Android는 PC에서 복사한 아주 큰 텍스트(Android가 넘기는 크기로 800 KB 넘음)를 휴대폰 클립보드에 넣지 않고 앱이 꺼지지 않음(0176). iOS의 최소 판은 13.0 그대로. App Store Connect에서 손으로 다시 낼 1.9.3(빌드 263142133, 2026-11-11에 1.9.2에서 옮김)은 첫 App Store 버전이라 What's New를 보내지 않고, 메모는 콘솔의 것(2026-10-29에 손으로 낸 것 그대로. 이 폴더의 `review_notes.txt` 틀(1.9.3에서 바뀌지 않음)과 위의 변형에서 만듦). 그 뒤 첫 App Store 버전으로 나간 것은 1.9.4(빌드 263160029)임.
- 1.9.4: 휴대폰·태블릿의 원격 화면에서 화면 키보드 위 키 막대의 '...' 줄(처음부터 펼쳐져 있음)에 Del 다음으로 지우기 키가 있음. 아이콘만 있는 키이고, 화면 낭독기는 '지우기'(영어 화면 "Backspace")라는 이름의 단추 하나로 읽음. 누르면 화면 키보드에 무엇이 남아 있든 PC에 Backspace를 보내고, 키 막대의 Ctrl·Alt·Shift·Win이 함께 걸림(Ctrl을 한 번 누르고 이 키면 Ctrl+Backspace). 누르고 있어도 되풀이하지 않음. iOS와 Android 모두(클라이언트 0183, 0185, 0187). iOS의 한글 키보드로 PC에 있던 글자를 지운 뒤 한글을 입력하면 앞에 1이 붙던 문제를 고침. 직접 입력한 1(1, 11, 가1, 1 다음에 한)은 그대로 감. 알려진 한계: PC의 글자를 키보드로 지운 바로 뒤, 아무것도 입력하지 않은 채 "1"과 한글을 한 번에 넣으면(붙여 넣기, 받아쓰기, 텍스트 대치) 1이 빠짐("1층" → "층", 0184, 0186). 키보드 자신의 지우기 키는 그대로이고, PC에 있던 글자에서는 한글 키보드로 가끔 아무것도 지우지 않을 수 있음(그때 키 막대의 지우기 키를 씀). 연결마다 첫 화면이 나오고 6초 뒤에 앱이 세션 메뉴의 '새로 고침'(영어 화면 "Refresh")을 한 번 스스로 보냄. 그 전에 사용자가 '새로 고침'을 누르거나 화면(모니터)을 고르거나 Android에서 녹화를 시작했으면 보내지 않음. 다시 연결되면 그 연결의 첫 화면 뒤에 한 번 더. 확대 배율, 보던 자리, 고른 화면은 그대로이고 6초쯤 화면이 한 번 다시 그려짐. PC는 그때의 화질 비율로 새 화면을 보내고 휴대폰의 디코더는 그대로이므로, 흐린 첫 화면이 늘 선명해진다고 쓰지 않음(0193, 0194). PC는 어느 판이든 됨. 데스크톱 앱은 바뀌지 않음. iOS의 최소 판은 13.0 그대로. 첫 App Store 버전으로 나간 것이 이 판임(빌드 263160029, 소유자가 App Store Connect에서 손으로 제출. 이 줄을 쓸 때는 1.9.3(빌드 263142133)을 다시 낼 계획이었음). 첫 App Store 버전에는 What's New 칸이 없어 이 판의 `whats_new.txt`는 App Store에 나가지 않음.
- 1.9.5: 휴대폰·태블릿의 원격 화면에서 키 막대의 Esc, Tab, PgUp, PgDn과 화살표 넷이 Ctrl·Alt·Shift 옆 윗줄에 늘 있음. 키 막대는 접힌 채 시작하고(1.9.4까지는 펼쳐진 채), 나머지 키(Fn, Win, 한/영, 한자, 홈(Home), End, Ins, Del, 지우기 키 등)는 '...'을 누르면 그 아래에 나옴. Fn은 그 줄을 F1–F12로 바꾸고 되돌림. 키가 보내는 것은 그대로(클라이언트 0212). '...'은 화면 낭독기에 "키 더 보기"/"키 접기"로 읽힘(0215). 화면 키보드가 떠 있는 동안 키 막대의 높이가 바뀌면 PC 화면을 포인터가 보이는 자리에 다시 맞추고(0214), 손으로 옮긴 화면은 포인터의 줄이 보일 만큼 위로만 올림(0216). 모니터가 둘 이상인 PC에서는 아래 막대의 모니터 단추(안의 숫자가 보이는 모니터)를 누르면 창 없이 다음 모니터로 바뀌고, 하나면 단추가 없음. 단추가 열던 창은 세션 메뉴(⋮)의 첫 항목 '화면 설정'(영어 화면 "Display settings", 0213). 마우스 모드에서 두 번 탭하고 끌다가 전화나 다른 손가락으로 끌기가 끊겨도 PC의 왼쪽 단추가 눌린 채 남지 않음(upstream #17641, 0204). iOS와 Android 모두. PC는 어느 판이든 됨. 이 판의 upstream의 작은 고침 18개와 우리 것 하나(보안 수정 둘: Windows 서비스의 레지스트리 복구 CVE-2026-131827, libzstd 1.6.0 CVE-2026-124851. 그리고 눌린 키, 끝날 때의 잠금, 연결 해제의 전달, 클립보드 채널과 파일 여러 개 복사, 휴대폰의 키 막대와 끌기, 데스크톱 세션 창의 크기. 0195–0211, 0226, 0243) 가운데 스토어 글에 쓴 것은 휴대폰의 키 막대와 끌기뿐이고(끌기는 App Store의 글에만. Play의 글에서는 500자에 맞추려고 뺌), 로그인해 두지 않은 Windows PC의 5분 종료(0217–0225)와 Windows 앱의 [모니터 2개로 보기], 그 창 사이의 끌기(0228–0232, 0259)는 Windows만의 것이라 쓰지 않음. 여러 창으로 보던 세션의 다시 연결(0227)은 휴대폰 앱에도 든 코드이나, 창이 하나인 휴대폰에서는 첫 재연결이 그 뒤의 재연결과 같은 길을 가게 될 뿐이라 쓰지 않음. iOS의 최소 판은 13.0 그대로.
- 1.9.5의 화면 키보드: 휴대폰·태블릿의 화면 키보드로 친 글은 친 그대로 PC에 들어감. 한글은 조합되는 동안 PC에서도 지우기와 글자로 함께 바뀜. Android는 천지인·두벌식·단모음(확인한 키보드는 Gboard이므로 스토어 글에도 Gboard라고 씀. 삼성 키보드는 확인하지 않았으므로 글에 쓰지 않음, 클라이언트 0245), iPhone·iPad는 두벌식·천지인(키보드를 열고 처음 치는 음절, PC에 있던 글자의 지우기, 스페이스에 붙던 1, 0244). iPhone에서 키보드 단추를 두 번 눌러도 키보드가 혼자 오르내리지 않음(0248). 글자를 치다가 PC 화면이나 키 막대를 누르면 다음 글자는 새 음절로 시작함. iOS와 Android 모두(0246, 0253). 아래 막대의 키보드 단추를 길게 누르면 켜지는 키보드 로그가 Android에도 있음. 켠 뒤에 친 글만 기기의 메모리에 있고 사용자가 복사할 때만 나감(0247, 0250). Android에서는 원격 화면에서 친 글을 배우지 말라고 키보드에 요청함(0251. 따르는지는 키보드에 달림. 이 요청 때문에 원격 화면에서 Gboard의 음성 입력이 꺼지므로, 음성 입력이 된다고 쓰지 않음. Play의 글은 음성 입력이 꺼진다는 것만 말하고, App Store의 글에는 요청도 음성 입력도 쓰지 않음). Android의 키보드가 영어와 한글 단어를 스스로 고치면 고친 대로 PC에 들어감(스페이스나 Enter에서. 영어는 1.9.4까지 이 앱에서 거의 고치지 않았음. Gboard에서 잼). 키 막대를 빠르게 눌러도 키가 빠지지 않음(upstream #17379, 0243). PC는 어느 판이든 됨.
- 1.9.5, 원격 화면: 앱이 화면(프레임) 자신의 크기로 그림(1.9.4까지는 PC가 알려 준 모니터 크기로 그려, 둘이 어긋나면 줄무늬나 겹친 화면이 됨). 세션 메뉴의 '새로 고침'(영어 화면 "Refresh")은 PC에 모니터의 위치와 크기를 다시 묻고 새 화면을 받음(클라이언트 0233–0236). 첫 화면 6초 뒤의 자동 새로 고침은 새 화면만 받음(1.9.4와 같음). 앱이 앞의 화면을 그리는 동안 온 마지막 화면을 버리지 않음(0240). 두 번째 모니터를 보다 끊겼다 이어져도 화면이 옴(0241, 0254). iOS와 Android 모두. PC는 어느 판이든 됨(PC가 1.9.4 이하면 다시 이어진 뒤 첫 번째 모니터의 화면이 6초쯤 남을 수 있음. PC가 1.9.5면 남지 않음, 0258). PC가 1.9.5면 1.9.4까지의 휴대폰·태블릿 앱도 '새로 고침' 한 번으로 바로잡힘(0237, 0238, 0255. PC 쪽의 것이라 스토어 글에 쓰지 않음). Windows 앱의 창에서 화면이 나온 뒤 마우스가 가지 않던 드문 경우(0242)도 휴대폰의 것이 아니라 쓰지 않음.
- 심사 메모(2026-10-28): iOS 앱은 세션을 녹화하지 않음(세션 메뉴의 녹화 항목은 PC가 녹화를 허락하면 보이지만 iOS에서는 아무것도 하지 않음). 앱 잠금은 기기에 따라 Face ID나 Touch ID. 로그인 실패 문구는 서버의 한국어 한 문장(`server/api/src/login.rs`의 `FAILURE_TEXT`)이고 앱이 그대로 보임. 데스크톱 계정 카드에서 로그아웃하면 앱이 요청 전에 그 PC를 계정에서 빼, 교직원 전용 서버에서는 연결을 받지 못함. App Review 계정의 데모 PC는 그 계정에 묶이지만 그 계정의 내 PC 목록에는 보이지 않고(1.9.2의 hjv-api, `GET /api/peers`가 빔), 그 PC에서 누른 계정 삭제는 서버가 거절하며(403 `demo_pc`), iPhone·iPad 앱에서 그 계정을 지워도 데모 PC는 남음. 최근 세션 카드의 메뉴에 터미널과 카메라 보기가 있고, Windows PC의 'Terminal (Run as administrator)'는 그 PC의 관리자 계정을 물음. PC 권한 설정의 'Enable camera'와 'Enable terminal'은 기본으로 켜져 있고 PC 주인이 끌 수 있음.
