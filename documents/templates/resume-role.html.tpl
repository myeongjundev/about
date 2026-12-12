<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>$name | $role</title>
  <meta name="description" content="$name의 부산 $role 이력서. $description">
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
      <h1>$name <span class="divider">|</span> <span class="role">$role</span></h1>
      <p class="doc-meta"><strong>부산 근무 희망</strong> · $focus</p>
    </header>

$projects

    <section class="doc-section">
      <h2>교육 및 학력</h2>
      <ul class="education">
$education
      </ul>
    </section>
  </main>
</body>
</html>
