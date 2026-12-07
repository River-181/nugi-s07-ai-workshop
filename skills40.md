# 스킬·플러그인 40선 (S07 AI 실습 워크숍)

2026-12-07 기준. ★는 River가 실제로 설치해 쓰는 것이다. 이름을 누르면 해당 저장소나 소개 페이지로 간다.

## 먼저 알아 둘 것

- 스킬은 AI에게 주는 매뉴얼 폴더이고, 플러그인은 스킬과 연결 도구를 담은 상자다. Claude.ai에서는 채팅창에 /를 치면 내 스킬이 보인다.
- 남이 만든 스킬은 설치 전에 SKILL.md와 스크립트를 한 번 열어 본다. 스킬은 AI가 컴퓨터에서 일하는 방식을 바꾸므로, 모르는 제작자의 것은 조심한다.
- 별 수는 인기 지표일 뿐 품질 보증이 아니다. 만든 곳과 마지막 push 날짜를 같이 봤다.
- 설치 칸의 /plugin 명령은 Claude Code에서 입력한다. 터미널이 낯설면 Claude.ai의 Plugins 메뉴나 폴더 zip 업로드를 쓰고, 막히면 운영진에게 물어보자.

## 리서치·문헌

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| ★ [last30days](https://github.com/mvanhorn/last30days-skill) | 주제 하나를 레딧·X·유튜브·해커뉴스 등에서 최근 30일 기준으로 훑어 요약해 준다 | 발표나 공모전 주제가 요즘 어떤 반응인지 빠르게 볼 때 | mvanhorn | /plugin marketplace add mvanhorn/last30days-skill 후 /plugin install last30days@last30days-skill | 별 81.6k · 마지막 push 12/7 (12/7 확인) |
| ★ [NotebookLM CLI·스킬 (nlm)](https://github.com/jacob-bd/gemini-notebook-mcp-cli) | 터미널에서 NotebookLM 노트북을 만들고 자료를 넣고 요약·퀴즈·팟캐스트까지 뽑는다 | 수업 자료 여러 개를 한 노트북에 넣고 시험 대비 퀴즈를 만들 때 | jacob-bd | uv tool install notebooklm-mcp-cli 후 nlm setup | 별 6.7k · 마지막 push 11/30 (12/7 확인) |
| [scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 논문 검색, 통계 분석, 과학 데이터베이스 조회를 스킬 묶음으로 준다 | 심리학 연구 설계나 선행연구 조사에서 분석 방법을 고를 때 | K-Dense-AI | 터미널에서 npx skills add K-Dense-AI/scientific-agent-skills | 별 59.8k · 마지막 push 11/30 (12/7 확인) |
| [claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) | 논문을 찾아 Zotero에 모으고 문헌 리뷰 초안까지 이어 주는 연구 도우미 | 졸업논문이나 학회 발표용 문헌을 정리할 때 (README는 이공계 연구자 중심이라 심리학에는 맞춰 써야 함) | Galaxy-Dawn | 저장소 README의 설치 스크립트 실행 (Claude Code) | 별 6.2k · 마지막 push 12/7 (12/7 확인) |
| [Google Workspace CLI (gws)](https://github.com/googleworkspace/cli) | 드라이브, 문서, 시트, 캘린더, 지메일을 에이전트가 직접 다루게 하는 도구와 스킬 40여 개 | 설문 응답 시트를 읽어 정리하거나 팀 드라이브 자료를 한꺼번에 찾을 때 | googleworkspace (커뮤니티판, 공식판 gwscli도 안내됨) | npm install -g @googleworkspace/cli 후 구글 로그인 | 별 32.7k · 마지막 push 12/5 (12/7 확인) |
| [Firecrawl MCP](https://github.com/firecrawl/firecrawl-mcp-server) | 웹페이지를 읽어 마크다운으로 가져오고 검색까지 해 주는 도구. 키 없이 쓰는 무료 호스팅 엔드포인트가 있다 | 기사나 보고서 웹페이지 여러 개를 한꺼번에 모아 정리할 때 | Firecrawl | README의 Hosted MCP 안내대로 엔드포인트 등록 (키 없는 무료판은 속도 제한) | 별 8.0k · 마지막 push 12/7 (12/7 확인) |

## 글쓰기·문서

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| ★ [문서 스킬 4종 (docx·pdf·pptx·xlsx)](https://github.com/anthropics/skills/tree/main/skills/docx) | 워드, PDF, 파워포인트, 엑셀 파일을 Claude가 직접 만들고 고친다 | 보고서를 .docx로, 발표를 .pptx로, 표를 .xlsx로 바로 뽑을 때 | Anthropic | Claude.ai는 설정에서 파일 생성을 켜면 자동. Claude Code는 /plugin install example-skills@anthropic-agent-skills | 별 205.3k · 마지막 push 12/4 (12/7 확인) |
| ★ [doc-coauthoring](https://github.com/anthropics/skills/tree/main/skills/doc-coauthoring) | 자료 모으기, 구조 잡기, 초안 쓰기, 독자 시점 점검까지 글쓰기 3단계를 같이 진행한다 | 레포트나 기획서를 처음부터 끝까지 같이 쓸 때 | Anthropic | 폴더를 zip으로 묶어 Claude.ai 스킬 업로드, 또는 example-skills 플러그인 | 별 205.3k · 마지막 push 12/4 (12/7 확인) |
| ★ [humanize-korean](https://github.com/epoko77-ai/im-not-ai) | AI가 쓴 한글에서 번역투와 기계적 문장 패턴을 찾아 자연스럽게 고친다 | 과제 초안이나 자기소개서의 AI 티를 점검할 때 (수업의 AI 사용 규정은 지킬 것) | epoko77-ai | /plugin marketplace add epoko77-ai/im-not-ai 후 /plugin install humanize-korean@im-not-ai | 별 6.9k · 마지막 push 12/5 (12/7 확인) |
| [humanizer](https://github.com/blader/humanizer) | 영어 글에서 AI 문체 패턴 26가지를 찾아 고친다 | 영문 과제나 영어 이메일 초안을 다듬을 때 | blader | /plugin marketplace add blader/humanizer 후 /plugin install humanizer@humanizer | 별 77.8k · 마지막 push 11/19 (12/7 확인) |
| [MarkItDown](https://github.com/microsoft/markitdown) | PDF, 워드, 파워포인트, 엑셀을 마크다운으로 바꿔 AI와 옵시디언에 넣기 좋게 만든다 | 강의 PDF를 볼트로 옮기거나 논문 PDF를 AI에게 읽힐 때 | Microsoft | pip install 'markitdown[all]' | 별 200.2k · 마지막 push 12/3 (12/7 확인) |

## 발표·디자인·시각화

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| ★ [frontend-design](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/frontend-design) | AI가 만든 웹페이지가 템플릿 티 나지 않게 디자인 방향부터 잡게 한다 | 공모전 소개 페이지나 포트폴리오 사이트를 만들 때 | Anthropic | /plugin install frontend-design@claude-plugins-official | 별 49.3k (공식 플러그인 저장소) · 마지막 push 12/7 (12/7 확인) |
| ★ [taste-skill](https://github.com/Leonxlnx/taste-skill) | 레퍼런스 이미지와 브라우저 확인을 거쳐 AI 티 나는 페이지를 피하는 디자인 스킬 | 랜딩 페이지를 만들었는데 밋밋하고 흔해 보일 때 | Leonxlnx | /plugin marketplace add Leonxlnx/taste-skill 후 /plugin install taste-skill@taste-skill | 별 126.5k · 마지막 push 12/4 (12/7 확인) |
| ★ [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 스타일 80여 종, 색 조합, 폰트 조합, UX 가이드라인을 검색해 화면 설계에 쓴다 | 앱이나 웹 시안을 만들 때 색과 글꼴을 근거 있게 고르고 싶을 때 | nextlevelbuilder | /plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill 후 /plugin install ui-ux-pro-max@ui-ux-pro-max-skill | 별 160.1k · 마지막 push 12/7 (12/7 확인) |
| [impeccable](https://github.com/pbakaus/impeccable) | 만든 화면에 polish, bolder 같은 명령으로 손보고 critique로 점검하는 디자인 어휘 모음 | 완성된 화면을 어디부터 고칠지 모를 때 | pbakaus (Paul Bakaus) | 터미널에서 npx impeccable install | 별 123.2k · 마지막 push 12/7 (12/7 확인) |
| [diagram-design](https://github.com/cathrynlavery/diagram-design) | 구조도, 흐름도, 타임라인을 54가지 유형의 깔끔한 HTML+SVG 그림으로 만든다 | 발표 슬라이드에 넣을 개념도나 연구 모형 그림이 필요할 때 | cathrynlavery | npx skills add cathrynlavery/diagram-design 또는 /plugin marketplace add cathrynlavery/diagram-design | 별 80.1k · 마지막 push 12/6 (12/7 확인) |

## 옵시디언·지식관리

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| ★ [obsidian-skills](https://github.com/obsidianmd/obsidian-skills) | 옵시디언의 위키링크, 콜아웃, Bases, Canvas 문법을 AI에게 가르친다. 웹페이지를 깨끗한 마크다운으로 받는 defuddle도 들어 있다 | AI가 볼트에 쓰는 노트가 옵시디언에서 깨지지 않게 할 때 | 옵시디언 조직 obsidianmd (kepano) | /plugin marketplace add kepano/obsidian-skills 후 /plugin install obsidian@obsidian-skills | 별 56.9k · 마지막 push 11/26 (12/7 확인) |
| ★ [graphify](https://github.com/Graphify-Labs/graphify) | 폴더 속 문서, 코드, 이미지를 읽어 지식 그래프로 만들고 질문에 답한다 | 수십 개 노트나 논문 폴더에서 주제별 연결 구조를 한눈에 보고 싶을 때 | Graphify-Labs | uv tool install graphifyy 후 graphify install | 별 157.9k · 마지막 push 12/6 (12/7 확인) |
| [Claudian](https://github.com/YishenTu/claudian) | 옵시디언 안에 Claude Code 같은 에이전트를 사이드 패널로 붙이는 커뮤니티 플러그인 | 터미널 없이 옵시디언 화면에서 바로 AI에게 노트 정리를 시킬 때 | YishenTu | 옵시디언 설정의 커뮤니티 플러그인에서 Claudian 검색 후 설치 (Claude Code는 따로 설치 필요) | 별 16.2k · 마지막 push 12/7 (12/7 확인) |
| [Copilot for Obsidian](https://github.com/logancyang/obsidian-copilot) | 옵시디언 안에서 AI와 대화하고 볼트 전체를 검색해 답을 받는 대표 플러그인 | 내 노트들에 대해 질문하고 싶을 때 | logancyang | 옵시디언 설정의 커뮤니티 플러그인에서 Copilot 검색 후 설치 | 별 8.1k · 마지막 push 12/6 (12/7 확인) |
| ★ [Notion MCP](https://github.com/makenotion/notion-mcp-server) | Claude에서 노션 페이지와 데이터베이스를 읽고 쓴다 | 팀 노션 위키 내용을 AI에게 정리시킬 때 | Notion (공식) | Claude.ai의 커넥터에서 Notion 연결 (Claude Code는 저장소 README의 MCP 설정) | 별 4.7k · 마지막 push 10/29 (12/7 확인) |

## 개발·자동화

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| ★ [context7](https://github.com/upstash/context7) | 라이브러리의 최신 공식 문서를 끌어와 AI가 옛날 문법으로 코드를 짜지 않게 한다 | 공모전 프로토타입을 만들다 에러가 반복될 때 | Upstash | /plugin install context7@claude-plugins-official | 별 66.0k · 마지막 push 12/7 (12/7 확인) |
| ★ [Playwright MCP](https://github.com/microsoft/playwright-mcp) | AI가 브라우저를 직접 열어 클릭하고 입력하고 화면을 확인한다 | 만든 웹앱을 자동으로 시험하거나 반복 웹 작업을 시킬 때 | Microsoft | /plugin install playwright@claude-plugins-official | 별 40.6k · 마지막 push 12/1 (12/7 확인) |
| ★ [ponytail](https://github.com/DietrichGebert/ponytail) | 필요한 만큼만 코드를 짜게 해서 불필요한 기능과 라이브러리가 붙는 것을 막는다 | 코딩 초보가 AI 코드를 받았는데 너무 길고 복잡할 때 | DietrichGebert | /plugin marketplace add DietrichGebert/ponytail 후 /plugin install ponytail@ponytail | 별 206.2k (생성 6월, 신생이지만 포크 11.9k) · 마지막 push 11/22 (12/7 확인) |
| [GitHub MCP](https://github.com/github/github-mcp-server) | Claude가 깃허브 저장소, 이슈, PR을 읽고 만든다 | 팀 프로젝트의 이슈 정리와 코드 리뷰를 맡길 때 | GitHub (공식) | /plugin install github@claude-plugins-official | 별 35.0k · 마지막 push 12/4 (12/7 확인) |

## 3D·미디어

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| [Blender 공식 연결 (Blender Lab MCP)](https://www.anthropic.com/news/claude-for-creative-work) | Claude에서 Blender를 말로 조작하고 Python API 문서를 찾아 준다 | 3D 모델이나 발표용 장면을 코딩 없이 만들어 볼 때 | Blender 개발진 (Anthropic 발표) | Claude 커넥터 목록에서 Blender 설치 후 Blender 쪽 애드온 별도 설치 (Blender 5.1 이상). AI가 만든 코드를 실행하므로 중요한 파일은 백업 | 공식 연결 (별 수 없음, Anthropic 글 12/7 확인) |
| [MCP for Blender (구 blender-mcp)](https://github.com/ahujasid/mcp-for-blender) | Claude와 Blender를 연결하는 커뮤니티 서버. 공식판이 나오기 전부터 가장 널리 쓰였다 | Blender 5.1 미만을 쓰거나 공식판이 맞지 않을 때 | ahujasid (Siddharth Ahuja) | 저장소 README의 한 줄 설치 스크립트 (기존 uvx blender-mcp도 계속 동작) | 별 37.7k · 마지막 push 12/4 (12/7 확인) |
| [dream-loop](https://github.com/achimala/dream-loop) | Blender와 이미지 생성, 비평 서브에이전트를 돌려 보기 좋은 3D 비주얼을 만든다 | 발표 표지나 포스터용 3D 이미지를 만들 때 (생성 9월의 신생 저장소라 참고용) | achimala | npx skills add achimala/dream-loop | 별 2.7k · 마지막 push 12/2 (12/7 확인) |
| [Remotion skills](https://github.com/remotion-dev/skills) | 리액트 코드로 영상을 만드는 Remotion을 AI가 잘 쓰게 하는 스킬 | 발표 오프닝 영상이나 모션 자막을 코드로 만들 때 | Remotion | Remotion 프로젝트 안에서 npx remotion skills add | 별 8.9k · 마지막 push 12/2 (12/7 확인) |
| ★ [Higgsfield](https://higgsfield.ai) | Claude 안에서 이미지, 영상, 3D를 생성하는 커넥터 | 공모전 홍보 영상이나 이미지 시안을 빨리 뽑을 때 (크레딧을 쓰는 유료 서비스) | Higgsfield | Claude.ai 커넥터에서 Higgsfield 연결 후 로그인 | 상용 서비스 (별 수 없음) |

## 계획·사고

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| ★ [mattpocock skills (grill-me 등)](https://github.com/mattpocock/skills) | 내 계획에 대해 AI가 끈질기게 질문해서 구멍을 찾아 준다 | 발표 구성안이나 연구계획서를 제출하기 전 점검할 때 | Matt Pocock | /plugin marketplace add mattpocock/skills 후 /plugin install mattpocock-skills@mattpocock | 별 341.5k · 마지막 push 12/6 (12/7 확인) |
| ★ [superpowers](https://github.com/obra/superpowers) | 아이디어를 질문으로 다듬고 계획을 세운 뒤 만들고 검증하는 순서를 지키게 한다 | 팀 프로젝트 기획을 코딩 전에 정리할 때 (brainstorming만 써도 충분) | obra (Jesse Vincent) | /plugin install superpowers@claude-plugins-official | 별 334.1k · 마지막 push 11/28 (12/7 확인) |
| [planning-with-files](https://github.com/OthmanAdi/planning-with-files) | 계획과 진행 상황을 파일로 남겨서 긴 작업 중 대화가 끊겨도 이어 가게 한다 | 며칠 걸리는 졸업작품이나 연구를 AI와 이어서 할 때 | OthmanAdi | npx skills add OthmanAdi/planning-with-files --skill planning-with-files -g | 별 28.4k · 마지막 push 12/6 (12/7 확인) |
| [i-have-adhd](https://github.com/ayghri/i-have-adhd) | AI 답변에서 결론을 먼저 말하고 군더더기를 줄여서 읽기 쉽게 한다 | 긴 답변을 읽다 지칠 때, 집중이 짧을 때 | ayghri | 저장소의 INSTALL.md 안내를 따른다 | 별 65.0k · 마지막 push 12/6 (12/7 확인) |
| [learning-output-style](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/learning-output-style) | 답을 바로 주지 않고 직접 해 보게 유도하는 학습용 출력 방식 | 코딩이나 통계를 배우는 중이라 정답보다 이해가 필요할 때 | Anthropic | /plugin install learning-output-style@claude-plugins-official | 별 49.3k (공식 플러그인 저장소) · 마지막 push 12/7 (12/7 확인) |

## 메타(스킬·플러그인 찾기와 만들기)

| 이름 | 한 줄 설명 | 이럴 때 | 만든 곳 | 설치 | 지표 |
|---|---|---|---|---|---|
| ★ [anthropics/skills](https://github.com/anthropics/skills) | Anthropic 공식 스킬 저장소. 문서 4종과 디자인, 스킬 제작 예제, 스킬 형식 명세가 있다 | 스킬이 어떻게 생겼는지 보고 내 것을 만들 때 | Anthropic | /plugin marketplace add anthropics/skills | 별 205.3k · 마지막 push 12/4 (12/7 확인) |
| ★ [Claude 플러그인 디렉터리](https://claude.com/plugins) | 공식 검증 표시가 붙은 플러그인 649개를 둘러보는 목록 | 어떤 플러그인이 있는지 먼저 구경하고 싶을 때 | Anthropic | Claude.ai는 사이드바 Plugins에서 Discover, Claude Code는 /plugin | 649개 등록 (12/7 확인, 설치 수는 표시 안 됨) |
| ★ [skill-creator](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator) | 대화로 내 스킬 초안을 만들고 시험해서 개선까지 해 주는 스킬 | 내가 자주 하는 작업을 나만의 스킬로 만들 때 | Anthropic | /plugin install skill-creator@claude-plugins-official | 별 49.3k (공식 플러그인 저장소) · 마지막 push 12/7 (12/7 확인) |
| [skills CLI (npx skills)](https://github.com/vercel-labs/skills) | npx skills add 저장소이름 한 줄로 여러 에이전트에 스킬을 설치한다 | GitHub에서 찾은 스킬을 빠르게 설치할 때 | Vercel Labs | 터미널에서 npx skills add 소유자/저장소 | 별 42.6k · 마지막 push 12/7 (12/7 확인) |
| [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | 스킬, 훅, 플러그인, 사례를 손으로 골라 모은 목록 | 새 스킬을 찾을 때 출발점으로 쓸 때 | hesreallyhim | 설치 없음 (목록 열람용) | 별 59.5k · 마지막 push 12/7 (12/7 확인) |
