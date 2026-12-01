<p align="center">
  <img src="assets/oh-my-science-banner.svg" alt="oh-my-science" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="#빠른-시작">빠른 시작</a> ·
  <a href="#논문과-그림">논문과 그림</a> ·
  <a href="docs/">문서</a>
</p>

<p align="center">
  <a href="https://github.com/eightmm/oh-my-science/actions/workflows/ci.yml"><img src="https://github.com/eightmm/oh-my-science/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
</p>

**oh-my-science**는 코딩 에이전트에서 문헌 리뷰, 과학 컴퓨팅, 논문 작성을
진행하는 프로젝트입니다. 공통 스킬은 PubMed 검색, 문헌 종합, 논문 준비를
연결합니다. PubMed 검색은 Codex, Antigravity CLI, Claude Code, OpenCode에서
검증했습니다. Codex 네이티브 플러그인에서는
더 넓은 카탈로그와 훅 기반 활성화, Goal 모드를 사용할 수 있습니다.

- 외부 지침의 열람과 실행 범위를 관리하는 감사된 스킬 카탈로그.
- 읽기 전용 공개 데이터 source contract 49개와 카탈로그 검색·연구 계획.
  실서비스 검증 범위는 출처마다 다릅니다.
- 재현 가능한 실행 기록과 독립 근거 검토.
- 승인 절차를 갖춘 로컬·원격 과학 컴퓨팅.

## 빠른 시작

### 공통 워크스페이스 스킬

여러 클라이언트에서 공통 워크플로를 사용하려면 Python 3.11 이상이 필요합니다.
저장소를 복제하고 기존 연구 프로젝트에서 스킬을 설정합니다.

```bash
git clone --recurse-submodules https://github.com/eightmm/oh-my-science.git
OH_MY_SCIENCE_ROOT="$PWD/oh-my-science"
cd /path/to/your/research-project
python3 "$OH_MY_SCIENCE_ROOT/scripts/configure_oh_my_science.py" codex .
```

사용할 클라이언트에 맞춰 호스트 인자를 선택하세요.

| 클라이언트 | 호스트 인자 |
| --- | --- |
| Codex 앱·CLI | `codex` |
| Antigravity CLI (`agy`) | `antigravity` |
| Claude Code | `claude` |
| OpenCode | `opencode` |

설정한 클라이언트에서 워크스페이스를 열고 로컬 MCP 명령을 확인한 뒤
`oh-my-science` 스킬을 호출하세요. “oh-my-science로 PubMed에서 PMID 16504092를
조회해줘” 또는 “oh-my-science로 문헌 리뷰를 계획해줘”로 시작할 수 있습니다.
호스트별 설정, 고정된 DeepMind 스킬 라우팅과
문제 해결은 [워크스페이스 설정](docs/OH_MY_SCIENCE.md)을 참고하세요.

### Codex 네이티브 플러그인

Codex 설치 프로그램은 모든 Codex 프로젝트에 플러그인을 등록합니다.

```bash
curl -fsSL https://raw.githubusercontent.com/eightmm/oh-my-science/main/scripts/install.sh | bash
```

설치에는 `curl`, Codex CLI, Git, 그리고 `uv` 또는 Python 3.11 이상이 필요합니다.
`uv`를 사용하면 관리형 Python 3.12 runtime을 기록합니다. Python 3.8 시스템에서는
먼저 `uv`를 설치하세요. Runtime은 표준 라이브러리만 사용합니다. 자세한 내용은
[설치 문서](docs/SETUP.md)를 참고하세요.

관리 대상 checkout은 `~/.codex-science`이며 설치는 사용자 전체에 적용됩니다.

새 Codex 작업에서 `/hooks`를 열고 `SessionStart`, `UserPromptSubmit`, `Stop`
hook을 한 번 신뢰 처리하세요. 이는 사람이 plugin command를 확인하는 보안
경계이며, 시작 문구를 입력해야 science mode가 활성화됩니다. Hook 신뢰는 정확한
bootstrap 정의에 묶여 있으므로, 그 정의가 바뀔 때만 `/hooks`를 다시 검토하면
됩니다. Hook script를 Codex에게 직접 실행하라고 요청하는 것은 hook 신뢰를
대신하지 않습니다.

```text
Start Codex Science
Codex Science 시작
```

명시적으로 종료하려면 `Stop Codex Science` 또는 `Codex Science 종료`를 입력합니다.

기존 설치에서 host bootstrap을 바꿔야 한다면 모든 Codex 작업과 앱을 닫은 뒤
아래 migration 명령을 사용합니다:

```bash
curl -fsSL https://raw.githubusercontent.com/eightmm/oh-my-science/main/scripts/install.sh | CODEX_SCIENCE_MIGRATION_ACK=all-codex-tasks-closed bash
```

Codex가 열린 상태에서는 확인 값을 사용하지 마세요. migration 뒤의 일반
runtime 업데이트에는 이 명령이 필요하지 않습니다.

## 사용법

워크스페이스 스킬은 이름으로 호출합니다. Codex 네이티브 플러그인에서는
시작 문구로 코디네이터를 활성화하면 필요한 감사된 카탈로그 스킬을 불러옵니다.

같은 작업에서 다음과 같이 이어서 요청할 수 있습니다:

```text
이 가설에 관한 최신 1차 문헌을 찾아줘.
가설을 반증할 수 있는 가장 작은 실험을 설계해줘.
결과를 분석하고 재현 가능한 artifact로 기록해줘.
최종 주장을 실행 기록과 대조해 검토해줘.
```

에이전틱 생명과학 예시:

```text
FinnGen, BioBank Japan, UKB/TOPMed에서 rs7903146과 2형 당뇨의 연관성을 비교해줘.
천식 locus의 후보 유전자를 genetics, eQTL, expression, pathway evidence로 우선순위화해줘.
가설에 맞는 공개 proteomics·microbiome dataset을 찾아 study design 적합도로 순위를 매겨줘.
```

대화형 작업은 턴마다 진행합니다. 여러 자동 continuation이 필요하면 새
작업에서 native `/goal`과 구체적인 완료 계약을 사용하세요:

```text
Codex Science 시작.
목표: 제공된 결과를 재현하고 검토된 보고서를 작성한다.
제약: 공개 source와 로컬 CPU만 사용하고 package를 설치하지 않는다.
완료 조건: 테스트 통과, 모든 주장에 저장된 evidence, 독립 review 통과.
```

Goal 실행은 완료되거나, 실제로 막히거나, 승인 gate에 도달할 때까지 계속됩니다.
필수적이지 않은 선호는 기본값을 선택하고, 알려진 결정은 한 번의 질문으로 묶어
묻습니다. Codex가 checkpoint를 자동 생성하므로 사용자가 science_checkpoint.py
명령을 직접 실행할 필요는 없습니다. Checkpoint에는 제어 metadata만 담깁니다.
prompt, credential, 비공개 데이터, 결론은 포함되지 않습니다.

결과는 `artifacts/<run-id>/`에 저장되며 `checkpoint.json`과 로컬 `index.md`를
포함합니다. 요청하면 offline `index.html`도 생성합니다. 주요 이미지는 대화에
표시하고, 보고서·표·notebook·로그·보조 figure는 클릭 가능한 링크로 제공합니다.
웹 배포는 필요하지 않습니다. 독립 review는 기록된 evidence를 검토합니다. 새 방법
개발과 설명되지 않는 연구 병목은 [Research Discovery
Loop](docs/RESEARCH_DISCOVERY.md)를 참고하세요. 이 루프의 CPU fixture는 일반적인
연구 성과를 입증하지 않습니다. [PheWAS acceptance run](examples/life-science-reviewed-run/)
에서 제한된 생명과학 workflow 사례를 볼 수 있습니다.

## 과학 컴퓨터 활용과 승인

로컬 Python, R, Julia, Jupyter, CPU·GPU, 기존 SSH host와 Slurm cluster를
사용할 수 있습니다. 원격 compute에는 cloud GPU 계정과 private object store도
포함됩니다. GUI·브라우저 desktop 자동화는 이 workflow의 범위 밖입니다. 읽기
전용 점검과 기존 환경의 소규모 작업은 바로 진행할 수 있고, 승인된 되돌릴 수 있는
단계는 반복 확인 없이 계속됩니다. Package 설치, 새 host 접속, private data 전송,
원격 job 제출, 유료 자원 사용에는 target, data 이동, 자원, 시간·비용 상한, output
경로와 취소 계획을 적은 승인 packet이 필요합니다. Credential은 실행 artifact에
저장하지 않습니다. 명령, 환경, job ID, 로그, 종료 상태, 비용, output hash는
`artifacts/<run-id>/`에 기록합니다. 자세한 내용은 [과학 컴퓨팅](docs/COMPUTE.md)을
참고하세요.

## 업데이트

Codex를 실행하기 전에 `CODEX_SCIENCE_AUTO_UPDATE`를 설정합니다:

| Mode | 작업 시작 / 최초 활성화 | 명시적 업데이트 |
| --- | --- | --- |
| `apply` (기본값) | 호환 runtime 검증·설치 | 새 활성화에 설치, 진행 중 run은 pin 유지 |
| `notify` | 알림만 표시 | 새 활성화에 설치, 진행 중 run은 pin 유지 |
| `off` | 확인 생략 | 새 활성화에 설치, 진행 중 run은 pin 유지 |

어느 mode에서나 `Codex Science 업데이트` 또는 `Update Codex Science`로
요청할 수 있습니다. 검증 실패 시 last-known-good runtime을 유지합니다. Host
bootstrap migration이나 repair가 안내된 경우에만 curl migration을 실행하세요.
활성 run은 runtime pin을 유지하므로 설치된 runtime을 적용하려면 새 작업을
엽니다. 분류와 runtime identity는 [설치 문서](docs/SETUP.md)를 참고하세요.

## 확인과 문제 해결

`codex plugin list`에서 plugin 상태가 `installed, enabled`인지 확인하세요.
활성화되지 않으면 새 작업에서 `/hooks`를 열어 hook 세 개를 신뢰하고
`Start Codex Science`라고 입력합니다.

### 알려진 제한

Codex 앱이나 작업을 닫으면 Codex Science는 **백그라운드에서 실행되지
않습니다**. Stop hook은 [openai/codex#20783](https://github.com/openai/codex/issues/20783)
때문에 경고만 하고 중단시키지 않습니다. `CODEX_SCIENCE_STOP_MODE=block`은
설치된 Codex에 upstream 수정이 포함된 뒤에만 호환성 시험용으로 유지됩니다.
openai/codex#20783이 재현되는 동안에는 켜지 마세요. 다른 Stop loop와 함께
사용하지 마세요. 세 hook을
모두 신뢰하지 않으면 같은 작업의 지속은 best effort입니다. `waiting_external`은
재개 방법을 기록하지만 작업이 닫힌 동안 polling하지 않습니다.

## 논문과 그림

`oh-my-science`에 대상 저널, 논문 유형, 투고 단계를 알려주면 원고와 그림
준비를 시작할 수 있습니다. Codex 네이티브 플러그인에서는
[`cx-write-scientific-manuscript`](authored-skills/write-scientific-manuscript/SKILL.md)를 직접 호출할 수도 있습니다.

```text
Nature Article 초회 투고용 Figure 1 패널과 범례를 계획해줘.
최종 제출에서 달라지는 요구사항과 공식 가이드도 알려줘.
```

[저널·출판사 가이드](authored-skills/write-scientific-manuscript/references/venue-selection.md)는
저널 16개와 출판사·학회 7곳을 다룹니다.
[공통 글쓰기·그림 가이드](authored-skills/write-scientific-manuscript/references/scientific-figures-and-writing.md)는
원고 섹션 구성, 패널 배치, 색각 접근성, 편집 가능한 내보내기를 다룹니다.
제출 가능 여부를 판단할 때는 현재 저널 지침을 확인합니다.

## 카탈로그와 데이터 출처

[감사된 카탈로그](catalog/inventory.json)에는 자체 작성 스킬, K-Dense-AI
워크플로, 일부 DeepMind 인프라 포인터가 포함됩니다.
Codex-native 스킬은 Google DeepMind 과학 스킬
세트, 교재 기반 수학·물리, 통계적 의사결정 분석, 생명과학 근거 종합,
분광학·분석화학, 과학 컴퓨팅, 그리고 ESMFold2, AlphaFold3, RFdiffusion,
BindCraft 같은 현재의 공개 모델을 위한 승인 gate 실행 workflow를 다룹니다.
각 스킬은 active/inactive로 감사됩니다. Inactive 스킬은 감사 사유를 보여 주며,
upstream 지침을 열람하려면 먼저 확인(acknowledgement)이 필요합니다. 읽기 전용
MCP는 `science_search_*`와 `science_plan_*`를 제공하며,
`scripts/science_tool.py`로도 같은 기능을 사용할 수 있습니다. [생명과학 source
지원표](docs/LIFE_SCIENCE_RESEARCH_SOURCES.md)를 참고하세요. 카탈로그에 있다는
사실만으로 실행 권한이 생기지는 않습니다.

Minibinder·항체 Fv·VHH 설계를 한 workflow로 진행하려면 Codex Science를
활성화하고 `$cx-binder-design-campaign`을 요청하세요.
[Campaign skill](authored-skills/binder-design-campaign/SKILL.md)은 타깃 준비,
최신 방법 검색, pilot, 설계, 후보 선별, 독립 리뷰를 연결합니다. 날짜가 기록된
방법 목록에는 BindCraft, RFantibody, BoltzGen, RFdiffusion3,
Proteina-Complexa 등이 있으며, 문서화된 descriptor로 새 방법을 추가합니다.
Offline 테스트는 기록 계약을 검증하며, 실제 모델 실행에는 환경·모델 자산·자원
범위에 대한 별도 승인이 필요합니다.

같은 provenance·review 흐름으로 다음 compute 묶음도 제공합니다.

| Skill | 작은 CPU 분석 | 외부 도구 실행 조건 |
| --- | --- | --- |
| `$cx-virtual-screening-campaign` | Compound 집계, 동률을 반영한 AP·enrichment, 전체 분모 | 준비된 구조와 승인된 docking/rescoring 엔진 |
| `$cx-protein-variant-evaluation` | WT·치환 매핑, 단백질별 순위와 assay·baseline 비교 | 승인된 서열·구조 모델과 고정된 점수 정의 |
| `$cx-trajectory-comparison` | 기존 observable series의 replica·block 오차와 drift | 승인된 trajectory reader; 새 simulation은 별도 범위 |

각 묶음은 최신 공식 방법을 검색하고 검토한 run-local descriptor로 확장합니다.
Offline 예제는 docking·PLM·MD 엔진을 실행한 결과가 아닙니다.

후속 묶음으로 hit-to-lead 후보 선정, binder developability, 단백질 engineering
피드백, MD·자유에너지 결과 분석, omics 표적 우선순위를 제공합니다. 공통 helper는
기존 backend로 작은 로컬 단계를 실행하고, 중단·실패 기록 보존과 변경된 의존 단계
재실행, assay CSV 연결, 실행파일·모델 자산의 실제 hash 수집을 지원합니다.
[실행·피드백 안내](docs/CAMPAIGN_WORKFLOWS.md)에 명령과 검증 범위를 설명했습니다.
Vina 어댑터는 기존의 정확한 작업 명세에 묶인 승인 경로를 사용하며, 과학 계산
엔진 자체를 번들로 설치하지 않습니다.

## 평가 현황

고정된 6개 문헌 작업 benchmark의 최신 기록인 Run40은 6개 중 5개를 완료했습니다
(95% Wilson 구간 43.6%-97.0%). full-protein-folding은 1800초에 timeout됐고,
policy 차단·provider capacity 실패·재실행은 없었습니다. 과거 Run30은 6개 중
5개를 완료했으며 standard-mrna는 provider policy 차단으로 중단됐습니다. 실행당
작업이 6개뿐이므로 이 결과로 추세를 입증할 수 없습니다. 실행별 근거와 한계는
[평가 문서](docs/EVALUATION.md)에 있습니다.

## 개발

```bash
git clone https://github.com/eightmm/oh-my-science.git
cd oh-my-science
./scripts/bootstrap.sh
./scripts/check.sh fast    # offline unit, catalog, plugin, and skill validation
./scripts/doctor.sh        # checkout, submodule, catalog, and environment diagnosis
./scripts/check.sh public  # optional live public-source smoke test
```

`doctor.sh`는 native source와 생성된 wrapper, 고정된 source 무결성을
검증합니다.

개발 checkout을 Codex marketplace로 등록하지 마세요. 실제 plugin은 위 curl
명령으로 설치하고, 이 checkout에서 `codex plugin marketplace add "$PWD"`를
실행하지 마세요.

## 라이선스

프로젝트의 원본 코드는 [MIT License](LICENSE)로 배포됩니다. 가져오거나
각색한 스킬은 upstream 라이선스를 유지합니다. K-Dense-AI 스킬은 개별
라이선스를 따르고, Google DeepMind 스킬은 Apache-2.0 및 CC-BY-4.0 attribution을
유지하며, upstream 라이선스 기록은 고정된 vendor 사본에 보존됩니다. 공개 교재와 분석화학 표준의 출처·라이선스는 [교재 출처](docs/TEXTBOOK_SOURCES.md)와
[분석화학 출처](docs/ANALYTICAL_SOURCES.md)에 기록되어 있습니다. 저장소 수준
파일은 개별 스킬이나 의존성의 라이선스를 덮어쓰지 않습니다.
