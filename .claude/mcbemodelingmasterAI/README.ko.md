# mcbemodelingmasterAI

**AI 코딩 에이전트가 마인크래프트 베드락 에디션(Bedrock Edition) 엔티티 모델을 코드로 만들 수 있게 해 주는, 실전에서 검증된 지식·스킬·도구 모음입니다.** 탈것, 몬스터, 드래곤, 비행기, 무기, 착용 아이템과 치장, 소품 — 큐브로 만드는 것이라면 무엇이든 대상입니다.

[English](README.md) | **한국어**

| | |
| --- | --- |
| ![데모 카트 Comet, 평상시](docs/images/comet_rest.png) | ![부스터를 연 Comet](docs/images/comet_boost.png) |
| ![데모 크리처 Drake, 평상시](docs/images/drake_rest.png) | ![날개를 편 Drake](docs/images/drake_spread.png) |

*두 모델 모두 이 레포를 위해 새로 만든 것이며, `examples/`의 스크립트만으로 생성하고 이 레포의 "게임과 똑같이 그리는" 렌더러로 그렸습니다. Blockbench도, 게임도 쓰지 않았습니다.*

> 안내: 레포 안의 문서·스킬·코드 주석은 모두 영어입니다(AI가 읽는 자료이기 때문입니다). 이 README만 한국어판을 함께 제공합니다.

## 이 레포는 무엇인가

AI는 베드락 `geo.json`을 쓸 줄 압니다. 혼자서는 못 하는 것은, **사람 아트 디렉터가 받아 주는 모델**을 만드는 일입니다. 곡선을 계단으로 쌓고, 폭이 바뀌는 곳마다 틈을 남기고, 아무도 못 볼 면에 그림을 그리고, **베드락이 모델을 x축으로 거울 반전해서 그린다**는 걸 몰라 글자를 반대편에 붙이고, 드래곤 날개를 널빤지로 만들어 놓고는 — "검사 전부 통과했습니다"라고 보고합니다.

이 레포는 그 단계를 넘어선 기록입니다. 레이싱 카트 4대와 손목시계, 손 장식을 실제 베드락 서버에 올렸고, 사람 아트 디렉터가 더 이상 반려하지 않을 때까지 몇 번이고 반려했습니다. 반려 하나하나가 규칙이 되었고, 검사할 수 있는 규칙은 검사 코드가 되었고, 검사로 볼 수 없는 것은 "AI가 반드시 직접 봐야 하는 렌더"가 되었습니다.

규칙은 카트를 만들며 배웠지만, 카트에 *관한* 규칙은 거의 없습니다. 큐브, 평면, 텍스처, 움직이는 부품, 그리고 베드락이 그것들을 그리는 방식에 관한 규칙입니다. `examples/`의 데모 드래곤이 그 증거입니다. 이 드래곤의 날개도 세 번 연속 반려당했고, AI가 바닐라 리소스팩을 열어 엔더 드래곤이 날개를 어떻게 만드는지 직접 본 뒤에야 통과했습니다.

## 사용법

**에이전트에게 [`AGENTS.md`](AGENTS.md)를 읽히세요.** 작업 종류에 맞는 스킬과 문서로 안내하는 입구 파일입니다.

```bash
git clone https://github.com/iMasterProX/mcbemodelingmasterAI
```

```bash
pip install numpy pillow
```

가시성 검사에는 Node.js(18 이상)가 필요합니다. 그다음 이런 식으로 시키면 됩니다.

> *mcbemodelingmasterAI의 AGENTS.md를 읽어. 베드락 에디션용 와이번 탈것을 큐브 200개 이하로 만들어 줘. 착지하면 날개를 접어야 해. 끝났다고 말하기 전에 모든 포즈의 렌더를 보여 줘.*

**Claude Code**라면 `skills/` 아래 폴더들을 프로젝트의 `.claude/skills/`(또는 `~/.claude/skills/`)에 복사해도 됩니다. 각 `SKILL.md`에 Claude Code가 요구하는 머리말이 들어 있고, 본문은 `docs/`를 가리킵니다.

도구를 직접 돌려 보려면:

```bash
python examples/build_demo_drake.py --check
```

```bash
python examples/build_demo_drake.py
```

```bash
python tools/preview/render_model.py examples/out/models/entity/drake.json examples/out/textures/entity/drake/drake_red.png drake.png --views front34,side,top --anim examples/out/animations/drake.animation.json --clip animation.drake.spread
```

```bash
python tools/inspect_model.py examples/out/models/entity/drake.json
```

## 가장 비싸게 배운 사실들

1. **베드락은 엔티티 모델을 x축으로 거울 반전해서 그립니다.** 큐브의 `east` UV는 x가 *작은* 쪽에, `west`는 x가 큰 쪽에 나타나고, 면 안에서 텍스처가 흐르는 방향도 반대입니다. JSON을 적힌 그대로 그리는 렌더러는 거짓말을 합니다. → [`docs/02`](docs/02-x-mirror-and-face-uv.md), [`data/face-mapping.json`](data/face-mapping.json)
2. **JSON 회전 `[rx, ry, rz]`는 오른손 좌표계의 `(-rx, ry, -rz)`, 적용 순서는 X → Y → Z**입니다. 애니메이션 회전은 바인드 포즈에 *더해집니다*. → [`docs/01`](docs/01-coordinates-and-rotation.md)
3. **계단식 금지.** 곡선은 기울인 큐브를 꼭짓점끼리 이어 만들고, 폭이 바뀌는 곳은 같은 기울기의 큐브를 벌려 잇고, 골짜기는 메웁니다. → [`docs/03`](docs/03-shape-rules.md)
4. **지파이팅을 피하려고 크기를 줄였다면, 그래서 생긴 옆면까지 칠하세요.** 안 그러면 균열처럼 보입니다. → [`docs/04`](docs/04-zfighting-and-seams.md)
5. **얇은 것(날개막·지느러미·잎·천)은 두께 0짜리 판 하나에 외곽선을 투명 픽셀로 잘라 낸 것**입니다(`entity_alphatest`). 양면은 *위치 기준으로* 똑같이 칠합니다 — 바닐라 엔더 드래곤의 날개가 이 방식입니다. → [`docs/07`](docs/07-creatures-weapons-props.md)
6. **변신 부품은 펼친 상태로 모델링하고, 바인드 포즈로 접고, 모든 포즈를 검사합니다.** → [`docs/08`](docs/08-transforming-parts-and-animation.md)
7. **아무도 못 보는 텍스처는 지우고, 보여 주려던 텍스처는 보이게 합니다.** → [`docs/09`](docs/09-visibility-and-texture-budget.md)
8. **사람이 손으로 고친 파일이 우선입니다.** 결함만 고치고, 지적받은 부분만 고칩니다. → [`docs/11`](docs/11-working-with-a-human-modeller.md)
9. **직접 보세요.** "검사 통과"는 "보기 좋다"가 아닙니다. → [`docs/10`](docs/10-verification-loop.md)

아트 디렉터가 실제로 한 말과 함께 기록한 실패 사례 28건: [`docs/14-failure-modes.md`](docs/14-failure-modes.md)

## 구성

| 경로 | 내용 |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | AI 입구 파일: 작업별 안내표, 절대 규칙, 작업 루프 |
| [`skills/`](skills) | 짧은 절차서 12개(`SKILL.md`): 기초, 조형 언어, 지파이팅과 이음매, UV와 텍스처, 탈것, 크리처·소품, 변신 부품, 가시성·용량, 검증, 사람의 수작업, 어태처블, 충돌 풋프린트 |
| [`docs/`](docs) | 이유·수치·사례를 담은 문서 19편 |
| [`data/`](data) | 같은 규칙·면 매핑·실패 사례·검수 체크리스트의 JSON판(`tools/build_data.py`로 생성) |
| [`tools/forge/`](tools/forge) | 빌더 라이브러리: 기울인 링크, 체인, 벌림 큐브, 팔각 기둥, 바퀴, 판; 모든 포즈의 형상 검사; UV 배치; 기능별 채색; 도색 변형; 애니메이션; 가시성 검사 |
| [`tools/preview/render_model.py`](tools/preview/render_model.py) | 모델을 **게임이 그리는 방식 그대로** 그리는 소프트웨어 렌더러. 임의 포즈, 탑승자 표시 가능 |
| [`tools/inspect_model.py`](tools/inspect_model.py) | 모든 `geo.json`용 린터. 사람이 Blockbench에서 저장한 파일도 검사: 뒤집힌(크기 음수) 큐브, 회전된 큐브 사이의 지파이팅, 아틀라스 밖 UV, 한쪽만 고친 흔적, 양면 판의 면 불일치 |
| [`examples/`](examples) | 완성된 빌더 2개 — *Comet*(카트: 탑승자, 바퀴, 변신 부스터, 도색 변형)과 *Drake*(크리처: 체인 척추, 턱, 관절 달린 알파 컷 날개, Molang 반복 동작) — 와 그 출력물 |
| [`evals/`](evals) | 에이전트 비교용 과제 10개와 채점표 |

## 모델 호환성 — 꼭 읽어 주세요

**이 레포는 Claude(Claude Code)로 작성했고 Claude에 맞춰 다듬었습니다.** 평범한 Markdown·JSON·Python과 약간의 Node라서 어떤 에이전트든 읽을 수 있습니다.

다만 저희가 가진 단 한 번의 직접 비교에서, **OpenAI Codex는 가장 강한 설정(관리자가 쓴 것은 *Astra*라 불리는 설정)에서도 — 규칙을 따르고, 모든 검사를 통과하고, 등록 작업을 빠짐없이 하고, 텍스처도 잘 그렸지만 — 차체는 결국 다시 만들어야 했습니다.** 자기 옆면이 드러나는 전면부, 앞바퀴 위에 떠 있는 큐브, 변신 패널을 가로지르는 지지대, 운전석에서 그대로 보이는 바퀴가 나왔습니다. Codex를 쓴다면 엔지니어링은 탄탄하되 **조형 디테일은 다소 떨어질 수 있다**고 예상하고, 로그보다 렌더를 더 엄격하게 검수하세요. 이것은 2026년 9월, 한 프로젝트에서 나온 단 하나의 사례이지 벤치마크가 아닙니다. Claude 자신의 실패도 똑같이 그대로 적어 두었습니다. → [`docs/17`](docs/17-model-compatibility-notes.md)

어떤 에이전트를 쓰든, AI는 모델을 *게임 안에서* 볼 수 없습니다. 비대칭 그림의 방향, 파티클 위치, 게임 조명 아래에서 색이 어떻게 보이는지는 사람 눈으로 확인해야 합니다.

## 범위와 정직성

- **베드락 에디션 전용**입니다(엔티티 지오메트리 `format_version` 1.16.0, 면별 UV). 자바 에디션 모델 내용은 없습니다.
- *field-proven(실전 검증)*은 출시되어 승인받았다는 뜻입니다: 카트 4대, 손목시계, 손 장식. 크리처·비행기·무기 안내는 같은 방법을 넓혀 적용하고 이 도구들과 데모 드래곤으로 확인한 것이며, **아직 출시 제품에서 검증되지는 않았습니다.** 문서마다 어느 쪽인지 밝혀 두었습니다.
- 좌석 높이나 바퀴 크기 같은 수치는 한 프로젝트의 값입니다. 방법은 가져가고 수치는 바꾸세요.
- 원 프로젝트의 게임 에셋은 포함하지 않았습니다. [`NOTICE.md`](NOTICE.md) 참고.

## 기여

게임에서 나온 교정이 여기 적힌 무엇보다 우선합니다. 여러분의 버전에서 틀린 규칙이 있거나, 직접 겪은 반려 사례(상대가 한 말과 승인받은 해법 포함)가 있다면 이슈나 PR을 열어 주세요. `AGENTS.md`, `docs/14`, `docs/15`를 고친 뒤에는 `python tools/build_data.py`를 실행해 주세요.

## 크레딧

- 아트 디렉션, 모든 반려, 그리고 규칙의 근거가 된 수작업 예시: **iMasterProX**
- 모델링·도구·글: **Claude**(Anthropic), Claude Code에서 작업
- 베드락용 공개 AI 학습 레포라는 아이디어: [boredape874/mcbejsonuimasterAI](https://github.com/boredape874/mcbejsonuimasterAI) (JSON UI)

## 라이선스

[MIT](LICENSE). Mojang·Microsoft와 무관합니다 — [`NOTICE.md`](NOTICE.md) 참고.
