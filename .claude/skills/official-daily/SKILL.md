---
name: official-daily
description: AI 데일리(1면 정부 지침 · 2면 LLM 기업 프로젝트 · 3면 한국 테크 기업 · 4면 해외 규제)를 공식 원문으로 편집해 data/daily.json에 넣을 때 사용
---
# 공식 출처 데일리 편집 (네 면)

목적: 한국 시간 20시 마감판 하나에 네 면을 채운다. 사실은 모두 공식 원문으로 확인한다.

입력: `state_tool.py plan`이 준 edition_date, window_start, window_end.

면 구성 (`faces`)
1. `gov` 정부 지침 — 마감 직전 24시간(전날 20:00~당일 20:00 KST)의 한국 정부 AI 규제·집행·국가 프로젝트. 최대 3건.
   - 출처: 과기정통부 보도자료(https://www.msit.go.kr/bbs/list.do?sCode=user&mPid=208&mId=307, 등록일 확인), 청와대 브리핑(https://www.president.go.kr/briefings), 정책브리핑 korea.kr, 국회 의안정보.
   - 단계 표기(stage): 입법예고/통과/시행 또는 공모/선정/착수. 같은 사안의 기업 대응은 `corp`, 없으면 `{"confirmed": false}`. 항목 형식: id, title, stage, gov{date, source_name, url, what}, corp, background?, changed, experiment.
2. `llm` LLM 기업 프로젝트 — OpenAI·Google·Anthropic·Amazon·Meta·SpaceXAI(xAI)·DeepSeek 등 회사별로 가장 최근 공식 발표 1건씩, 현황판처럼 갱신. 최대 6건. `as_of`에 갱신 시각.
   - 출처: openai.com/news, blog.google, deepmind.google, anthropic.com/news(대표 에세이 포함), aboutamazon.com, ai.meta.com/blog, x.ai/news, api-docs.deepseek.com.
   - 이전 마감판과 같은 발표면 그대로 두지 말고 더 새 공식 발표가 있는지 먼저 찾는다.
3. `kr` 한국 테크 기업 — 네이버·카카오·SKT·KT·LG유플러스·LG AI연구원·삼성전자·업스테이지 등 최근 3일 공식 발표. 최대 5건.
   - 출처: 각 사 뉴스룸(navercorp.com/media/pressReleases, news.sktelecom.com, kakaocorp.com/page/presskit/press-release 등), 정부 문서에 기업이 공식 명시된 경우 그 문서.
4. `intl` 해외 규제 — 한국 밖 정부·국제기구의 AI 규제·집행·정책(EU AI Act, 미국 백악관·상무부·NIST, 영국 DSIT·AI Security Institute, 일본 내각부·경제산업성, UN, OECD, G7 등) 최근 3일. 최대 4건. 2026-12-03 마감판부터 적용(지난 마감판은 고치지 않는다).
   - 찾기: Reuters·AP·Financial Times·Bloomberg·BBC·New York Times·Wall Street Journal 등 공신력 있는 매체의 기술·정책 보도로 후보를 찾는다.
   - 확인: 사실과 날짜는 공식 원문에서 — 유럽연합 집행위원회(commission.europa.eu, digital-strategy.ec.europa.eu)·EUR-Lex, whitehouse.gov, commerce.gov·nist.gov, gov.uk, 일본 내각부·경제산업성(cao.go.jp, meti.go.jp), oecd.ai, un.org 등. 공식 원문이 없으면 싣지 않는다(excluded에 사유).
   - 항목 형식: id, region(EU·미국·영국·일본·UN·OECD 등), stage(입법예고/통과/시행/지침/행정명령 등), title, date, source_name, url(공식 원문), what, why, korea_impact, press?[[매체, url, 날짜]], changed, experiment. why와 korea_impact는 필수(병합 도구가 검사).

공통 규칙
- llm·kr 항목 형식: id, company, title, date(발표일), source_name, url(https 공식 원문), links?[[이름, url]], what, why, korea_impact?, changed, experiment. gov 항목에도 why를 넣는다.
- 언론 기사는 후보 찾기와 `press` 보충 링크로만 쓰고, 날짜·내용은 공식 원문에서 확인한다. 어느 면이든 공신력 있는 매체 보도가 있으면 `press`에 [매체, https 주소, 날짜]로 붙일 수 있다. 미국·유럽 발표는 KST로 환산.
- 모든 면의 모든 항목에 `why`(왜 중요한가)를 쓴다: 이 발표가 큰 흐름(규제 방향, 기술 경쟁, 시장·일자리, 안전·권리)에서 어떤 위치인지, 다음 단계로 무엇을 지켜봐야 하는지 2~4문장.
- 4면(필수)과, 해당되면 다른 면에도 `korea_impact`(한국 기업·사회에 미치는 영향)를 쓴다: 해당 지역에 제품·서비스를 내는 한국 기업(반도체·플랫폼·통신·가전·게임 등)이 지켜야 할 의무와 일정, 수출·공급망·투자에 주는 변화, 한국 정부 정책(AI 기본법 등)과의 비교·연동, 이용자·노동자 등 사회에 주는 영향 2~4문장.
  - 해설은 공식 원문에 적힌 사실(적용 대상, 의무, 시행일)에서 추론한 것만 쓴다. 특정 기업이 영향을 받는다고 단정하려면 그 기업이나 정부의 공식 문서가 있어야 하고, 없으면 업종 수준으로 쓴다. 수치·전망은 출처가 있을 때만. 화면에는 '편집 해설'로 표시된다.
- 각 항목에 학습자 수준(파이썬·pandas·머신러닝 초급) 실험 아이디어 하나.
- 결과: 한 면이라도 항목이 있으면 `ok`, 모두 비면 `empty`, 출처 접근 자체가 막히면 `failed`(error 기록). 면 단위로 막혔으면 그 면에 `status: "failed"`.
- 테스트·가짜 기사 금지. 인용은 15단어 미만 1회, 나머지는 직접 요약.
- `state_tool.py merge-daily`로 병합(같은 날 중복 발행 차단, 원문 없는 llm·kr·intl 항목, why·korea_impact 없는 intl 항목, https가 아닌 보도 링크 거부).
