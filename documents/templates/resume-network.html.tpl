<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>$name | 신입 네트워크 엔지니어</title>
  <meta name="description" content="$name의 부산 신입 네트워크 엔지니어 이력서. 패킷과 방화벽 규칙을 대조한 과정, 설정 변경 전후의 통신과 웹 응답을 확인한 기록입니다.">
  <meta name="color-scheme" content="light dark">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="document.css?v=$css_version">
  <style>
    .doc-head h1 { display: block; text-wrap: balance; }
    .doc-head .role { display: inline-block; font-size: .76em; }
    .doc-head .divider { color: var(--accent); font-weight: 400; }
    .doc-section h2 { display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: 2px 12px; }
    .doc-section h2 .doc-period { font-weight: 400; }
    .doc-section .doc-entry:first-of-type { margin-top: 10px; }
    .doc-summary { color: var(--ink); background: var(--accent-soft); padding: 10px 14px; border-radius: 8px; }
    .education { list-style: none; margin: 0; padding: 0; }
    .education li { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 0 12px; margin: 4px 0; font-size: 15px; }
    @media (max-width: 640px) {
      .doc-tabs { flex-basis: auto; }
      .doc-tabs a { padding: 6px 4px; }
      .doc-links a { display: inline-flex; align-items: center; min-height: 40px; }
      .doc-links { row-gap: 0; }
    }
    @media print {
      .doc-head h1 { font-size: 21pt; }
      .doc-section { margin-top: 12px; }
      .doc-section h2 { font-size: 13pt; margin-bottom: 4px; padding-bottom: 3px; }
      .doc-entry { margin-top: 10px; }
      .doc-body { margin-bottom: 4px; }
      .doc-summary { padding: 0; background: none; }
      .education li { font-size: 10pt; margin: 1px 0; }
    }
  </style>
</head>
<body>
  <a class="skip-link" href="#doc">본문으로 바로 가기</a>
  <nav class="doc-bar" aria-label="관련 문서">
    <a class="doc-back" href="index.html">← 포트폴리오</a>
    <div class="doc-tabs">
      <a href="resume.html">종합 이력서</a>
      <a href="https://github.com/myeongjundev">GitHub 프로필</a>
    </div>
  </nav>
  <main class="doc" id="doc">
    <header class="doc-head">
      <h1>$name <span class="divider">|</span> <span class="role">신입 네트워크 엔지니어</span></h1>
      <p class="doc-meta"><strong>부산 근무 희망</strong> · 관심 분야는 네트워크 보안과 인프라 운영입니다.</p>
    </header>

    <section class="doc-section">
      <h2>해담시청 SOAR</h2>
      <article class="doc-entry">
        <div class="doc-entry-head">
          <h3>팀 프로젝트 · 방화벽 장애 진단</h3>
          <time class="doc-period" datetime="2026-10-20">2026.10.20</time>
        </div>
        <p class="doc-body">4인 팀의 팀장으로 pfSense와 OpenVPN을 이용해 실습망을 구성하고 통합 시험을 조율했습니다.</p>
        <p class="doc-body">패킷을 캡처해 보니 ping 요청은 대상에 도착했지만 응답이 없었습니다. 캡처 내용과 pfSense 방화벽 규칙을 대조해 허용할 ICMP 유형을 응답(Echo Reply)에서 요청(Echo Request)으로 바꿨습니다.</p>
        <p class="doc-summary">수정 후 같은 경로에서 다시 보낸 ping 4회에 모두 응답이 왔습니다.</p>
        <p class="doc-links"><a href="https://github.com/NoBugs-Aleph/aleph-soar-public/blob/adc1ba96aadd63c99e9f672a367baff28f0a0bcc/docs/member-contribution.md">팀 기여 기록 · 10월 20일 장애 진단</a></p>
      </article>

      <article class="doc-entry">
        <div class="doc-entry-head">
          <h3>개인 재현 랩 · 차단과 복구 확인</h3>
          <time class="doc-period" datetime="2026-11-10">2026.11.10</time>
        </div>
        <p class="doc-body">개인 랩에서 두 클라이언트로 포털에 접속했습니다. 차단 대상의 요청만 시간 초과로 끝났고 정상 사용자는 HTTP 200을 받았습니다. 운영자 승인 후 방화벽과 포털의 차단을 해제하자 양쪽 모두 HTTP 200을 받았습니다.</p>
        <p class="doc-links"><a href="https://github.com/myeongjundev/haedam-soar-portfolio/blob/91806511c09af2d23d6a5dd56f1ef8b43c0c371e/docs/s10-results-20261110.md">개인 랩 기록 · 차단 전후와 복구 결과</a></p>
      </article>
    </section>

    <section class="doc-section">
      <h2>NetProof · 라우팅과 ACL 시뮬레이션 <span class="doc-period">$netproof_period</span></h2>
      <p class="doc-body">실습 목표와 변경 범위는 제가 정하고, 과제 구현은 AI 도구인 Codex에 맡겼습니다. 저는 코드와 시험 결과를 검토한 뒤 병합했습니다.</p>
      <p class="doc-body">두 설정 모두 HTTPS를 허용하고 SSH를 막았습니다. HTTPS만 허용한 설정은 DNS와 ping까지 막았고, SSH만 차단한 설정은 시험한 다른 통신에 영향을 주지 않았습니다. 학습용 모델에서 계산한 결과이며 실제 pfSense 장비와 대조하지 않았습니다.</p>
      <p class="doc-links">
        <a href="https://github.com/myeongjundev/netproof/pull/54">과제 구현과 검토 기록</a>
        <a href="https://netproof-vert.vercel.app/#/fix/fix-01">ACL 실습 열기</a>
        <a href="https://github.com/myeongjundev/netproof/blob/0511a3f3f363b069c920e556e20a25b2e54514c8/docs/release-v1.0.md">시뮬레이션 검증 범위</a>
      </p>
    </section>

    <section class="doc-section">
      <h2>CLOV · 웹 컨테이너의 접속 오류 해결 <span class="doc-period">$clov_period</span></h2>
      <p class="doc-body">로그인 주소 <code>/login</code>을 직접 열면 HTTP 404가 발생했습니다. Nginx의 <code>try_files</code> 규칙을 수정하고 웹 컨테이너 이미지를 다시 빌드했습니다. <code>/login</code>은 HTTP 200을 반환했고, 존재하지 않는 정적 파일은 계속 404를 반환했습니다.</p>
      <p class="doc-links"><a href="https://github.com/Pickeslog/clov-web/pull/161">Nginx 설정 변경과 경로별 응답 확인</a></p>
    </section>

    <section class="doc-section">
      <h2>교육 및 학력</h2>
      <ul class="education">
$education
      </ul>
    </section>
  </main>
</body>
</html>
