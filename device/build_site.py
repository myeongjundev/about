#!/usr/bin/env python3
"""Build the static T12 site from approved public content."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def missing(value: object) -> bool:
    return value is None or value == "" or value == [] or value == {}


def value_or_todo(value: object, draft: bool, label: str = "확정 필요") -> str:
    if not missing(value):
        return esc(value)
    if not draft:
        raise ValueError(label)
    return f'<span class="todo" data-draft="true">{esc(label)}</span>'


def safe_href(value: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme and parsed.scheme not in {"https", "mailto"}:
        raise ValueError(f"허용되지 않은 링크 형식: {value}")
    return esc(value)


def section_head(title: str, note: str | None = None) -> str:
    note_html = f"\n          <p>{esc(note)}</p>" if note else ""
    return f"""        <div class="section-head">
          <h2>{esc(title)}</h2>{note_html}
        </div>"""


def render_project_rail(data: dict[str, object]) -> str:
    projects = []
    work_ids = set()

    for item in data.get("works") or []:
        if item.get("status") != "published":
            continue
        work_ids.add(item["id"])
        projects.append(
            {
                "target": f"work-{item['id']}",
                "period": item.get("period") or "",
                "kind": item.get("kind") or "",
                "title": item["title"],
                "visual": item.get("visual"),
            }
        )

    for item in data.get("experience") or []:
        if item.get("status") != "published" or item["id"] in work_ids:
            continue
        gallery = item.get("gallery") or []
        projects.append(
            {
                "target": f"experience-{item['id']}",
                "period": item.get("period") or "",
                "kind": item.get("role") or "",
                "title": item["title"],
                "visual": gallery[0] if gallery else None,
            }
        )

    # 카드가 늘어도 마지막 카드(330px)가 낮은 창(560px) 안에 남게 간격을 줄인다.
    stack_step = min(25, (560 - 330 - 28) // max(1, len(projects) - 1))
    cards = []
    for index, item in enumerate(projects, start=1):
        visual = item.get("visual")
        image = ""
        image_class = ""
        if visual:
            image_class = " has-image"
            image = (
                f'<img src="{safe_href(visual["src"])}" alt="" '
                f'width="{esc(visual["width"])}" height="{esc(visual["height"])}" '
                'loading="lazy" decoding="async">'
            )
        cards.append(
            f'''        <a class="build-card" href="#{esc(item['target'])}" style="--stack-order: {index - 1}; --stack-top: {28 + (index - 1) * stack_step}px">
          <span class="build-card-visual{image_class}" aria-hidden="true">
            {image}
            <span class="build-card-number">{index:02d}</span>
            <span class="build-card-mark">VIEW ↗</span>
          </span>
          <span class="build-card-meta mono"><span>{esc(item['period'])}</span><span>{esc(item['kind'])}</span></span>
          <strong>{esc(item['title'])}</strong>
        </a>'''
        )

    if not cards:
        return ""

    return f'''    <section class="build-reel" aria-labelledby="build-reel-title">
      <div class="build-reel-head">
        <p class="mono">SELECTED BUILDS</p>
        <span class="mono">01—{len(cards):02d}</span>
      </div>
      <h2 id="build-reel-title">만들고 끝까지 확인한 작업</h2>
      <p class="build-reel-intro">실제 화면과 결과가 남아 있는 작업을 골랐습니다.</p>
      <div class="build-stack">
{chr(10).join(cards)}
      </div>
    </section>'''


# 처음 온 사람이 결과물부터 보도록 대표작을 맨 앞에 둔다. 이야기·숫자는 그 뒤에서 근거를 채운다.
SECTION_ENTRANCES = (
    ("work", "대표작"),
    ("story", "이야기"),
    ("numbers", "숫자"),
    ("experience", "경력"),
    ("documents", "문서"),
)


def render_entrances(variant: str = "side") -> str:
    rail = variant == "rail"
    indent = "    " if rail else "      "
    items = []
    for index, (anchor, label) in enumerate(SECTION_ENTRANCES, start=1):
        items.append(
            f'''{indent}    <li>
{indent}      <a href="#{anchor}">
{indent}        <span class="nav-index mono" aria-hidden="true">{index:02d}</span>
{indent}        <span class="entrance-copy">{esc(label)}</span>
{indent}        <span class="arrow" aria-hidden="true">↗</span>
{indent}      </a>
{indent}    </li>'''
        )

    classes = "entrances entrances-rail" if rail else "entrances"
    label_text = "섹션 바로가기" if rail else "바로 가기"
    return f'''{indent}<nav class="{classes}" aria-label="{label_text}">
{indent}  <div class="entrances-head">
{indent}    <span>바로 가기</span>
{indent}  </div>
{indent}  <span class="entrance-indicator" aria-hidden="true"></span>
{indent}  <ol>
{chr(10).join(items)}
{indent}  </ol>
{indent}</nav>'''


# 직무별 페이지는 웹 전용이다. 종합 이력서의 PDF·DOCX와 분리한다.
ROLE_RESUMES = (
    ("네트워크 엔지니어 이력서", "resume-network.html", "M8 3h8v5H8z M3 16h7v5H3z M14 16h7v5h-7z M12 8v4 M6.5 16v-4h11v4"),
    ("풀스택 개발자 이력서", "resume-fullstack.html", "m7 7-5 5 5 5 M17 7l5 5-5 5 M14 4l-4 16"),
)


def render_resume_choices(general_href: str | None = None) -> str:
    items = list(ROLE_RESUMES)
    if general_href:
        items.append(("종합 이력서", general_href, "M5 3h9l5 5v13H5z M14 3v5h5 M9 12h6 M9 16h6"))
    links = []
    for label, href, icon in items:
        links.append(
            f'<a href="{safe_href(href)}">'
            f'<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18"><path d="{icon}"/></svg>'
            f'{esc(label)}<span aria-hidden="true">→</span></a>'
        )
    title = "이력서 바로가기" if general_href else "직무별 이력서"
    return f'<nav class="resume-choices" aria-label="{title}">{"".join(links)}</nav>'


def render_cta(data: dict[str, object], variant: str) -> str:
    """첫 화면에는 직무별·종합 이력서를, 하단에는 기존 종합 이력서 바로가기를 둔다."""
    buttons = []
    documents = data.get("documents") or []
    resume = next((item for item in documents if item.get("label") == "이력서"), None)
    web_href = resume.get("webHref") if resume else None
    choices = render_resume_choices(web_href) if variant == "hero" else ""
    if web_href:
        if variant == "footer":
            buttons.append(f'<a class="cta-primary" href="{safe_href(web_href)}">종합 이력서</a>')
    elif resume and resume.get("pdfHref"):
        buttons.append(f'<a class="cta-primary" href="{safe_href(resume["pdfHref"])}">이력서 PDF</a>')
    contact = data["profile"].get("contact")
    if contact:
        buttons.append(f'<a class="cta-secondary" href="{safe_href(contact["href"])}">{esc(contact["label"])}</a>')
    english = next((item for item in documents if item.get("lang") == "en" and item.get("webHref")), None)
    if english:
        buttons.append(f'<a class="cta-text" href="{safe_href(english["webHref"])}" lang="en">English résumé</a>')
    if not buttons:
        return choices
    return choices + f'<p class="cta cta-{variant}">{"".join(buttons)}</p>'


def render_sidebar(data: dict[str, object], draft: bool) -> str:
    profile = data["profile"]
    technologies = profile.get("technologies") or {}
    evidence = profile.get("technologyEvidence") or {}
    stack = []
    for category, items in technologies.items():
        used = f'<span class="stack-used">{esc(evidence[category])}</span>' if evidence.get(category) else ""
        stack.append(
            f'<span><span class="mono muted">{esc(category)}</span><span>{esc(" · ".join(items))}{used}</span></span>'
        )

    education = "<br>".join(
        f"{esc(item['name'])}"
        + (f" · {esc(item['org'])}" if item.get("org") else "")
        + f" <span class=\"mono muted\">{esc(item['period'])}</span>"
        for item in profile.get("education") or []
    )
    contact = profile.get("contact")
    if contact:
        contact_html = f'<a href="{safe_href(contact["href"])}">{esc(contact["label"])}</a>'
    else:
        contact_html = value_or_todo(None, draft, "공개 연락 수단 확정 필요")

    # 이름 위 한 줄은 지금 무엇을 하고 있는지다. 교육의 첫 항목(진행 중인 과정)에서 가져온다.
    context = ((profile.get("education") or [{}])[0]).get("name") or ""

    return f"""    <div class="side-column">
    <aside class="side">
      <header class="intro">
        <div class="profile-topline">
          <span class="profile-context">{esc(context)}</span>
          <button class="theme-toggle" type="button" aria-pressed="false">
            <span class="theme-icon" aria-hidden="true">◐</span><span class="theme-label">Dark mode</span>
          </button>
        </div>
        <h1>{esc(profile['name'])}</h1>
        <p class="role">{esc(profile['role'])}</p>
        <p class="tagline">{value_or_todo(profile.get('tagline'), draft, '본인이 쓸 한 줄 소개')}</p>
        {render_cta(data, "hero")}
        <section class="how-i-work" aria-label="일하는 방식">
          <p class="how-title">일하는 방식</p>
          <ol>
            <li><span class="how-step">설계</span><span>처음 보는 사람이 막힌 곳을 기록해 문제를 다시 정의합니다.</span><span class="how-proof">ExplainSOC</span></li>
            <li><span class="how-step">구현</span><span>화면·서버·인증을 하나의 서비스로 연결합니다.</span><span class="how-proof">CLOV · 7번 다이어리</span></li>
            <li><span class="how-step">검증</span><span>배포본을 모바일·키보드·외부 전송까지 자동으로 검증합니다.</span><span class="how-proof">ExplainSOC</span></li>
          </ol>
        </section>
      </header>

{render_entrances()}

      <dl class="facts">
        <div><dt>방향</dt><dd>{esc(profile['direction'])}</dd></div>
        <div><dt>기술</dt><dd class="stack">{''.join(stack)}</dd></div>
        <div><dt>교육</dt><dd>{education}</dd></div>
        <div><dt>연락</dt><dd>{contact_html}</dd></div>
      </dl>
    </aside>
{render_project_rail(data)}
    </div>"""


def render_story(data: dict[str, object], draft: bool) -> str:
    story = data["story"]
    segments = []
    for index, segment in enumerate(story["segments"], start=1):
        pair = ""
        paired = [
            item for item in data["numbers"] if item.get("linkedSegment") == segment["id"]
        ]
        if paired:
            pair = f'<p class="pair">↔ 숫자 · 「{esc(paired[0]["label"])}」</p>'
        segments.append(
            f"""        <article class="stage reveal" id="story-{esc(segment['id'])}">
          <span class="stage-index" aria-hidden="true">0{index}</span>
          <div class="stage-meta">
            <time class="mono date" datetime="{esc(segment['date'])}">{esc(segment['period'])}</time>
            <span class="stage-name">{esc(segment['stage'])}</span>
            <span class="spacer"></span>
            <span class="ability">드러난 능력 · {esc(segment['ability'])}</span>
          </div>
          <p class="summary">{esc(segment['summary'])}</p>
          <p class="body">{esc(segment['body'])}</p>
          {pair}
        </article>"""
        )
    return f"""      <section id="story">
{section_head('이야기', '고난에서 다시 시작한 날을 거쳐 지금의 학습 방식으로 이어집니다.')}
        <p class="lead lead-opening">{value_or_todo(story.get('firstSentence'), draft, '본인이 쓸 첫 문장')}</p>
{chr(10).join(segments)}
        <p class="lead closing">{value_or_todo(story.get('lastSentence'), draft, '본인이 쓸 마지막 문장')}</p>
      </section>"""


def render_numbers(data: dict[str, object], draft: bool) -> str:
    cards = []
    story_titles = {
        str(segment["id"]): str(segment["stage"])
        for segment in data["story"]["segments"]
    }
    for index, item in enumerate(data["numbers"], start=1):
        detail = f'<span class="label-detail">{esc(item["detail"])}</span>' if item.get("detail") else ""
        linked_segment = item.get("linkedSegment")
        linked = ""
        if linked_segment:
            linked_title = story_titles[str(linked_segment)]
            linked = f'<span class="pair">↔ 이야기 · 「{esc(linked_title)}」</span>'
        progress = None
        value = str(item.get("value") or "")
        match = re.search(r"(\d+)\s*/\s*(\d+)", value)
        if match and int(match.group(2)):
            progress = round(int(match.group(1)) / int(match.group(2)) * 100)
        elif value.endswith("%") and value[:-1].isdigit():
            progress = int(value[:-1])
        bar = "" if progress is None else f'<span class="metric-bar" aria-hidden="true"><span style="--progress: {progress}%"></span></span>'
        cards.append(
            f"""          <article class="metric reveal">
            <span class="metric-index mono">0{index}</span>
            <span class="value">{value_or_todo(item.get('value'), draft, '집계 필요')}</span>
            <span class="label">{esc(item['label'])}</span>
            {detail}
            {bar}
            <span class="source">근거 · {value_or_todo(item.get('supports'), draft, '근거 능력 필요')}<br>출처 · {esc(item['source'])}<br>기준 · {value_or_todo(item.get('asOf'), draft, '기준일 필요')}<br>집계 범위 · {value_or_todo(item.get('denominator'), draft, '분모 정의 필요')}</span>
            {linked}
          </article>"""
        )
    return f"""      <section id="numbers">
{section_head('숫자', '회복탄력성과 과제지속력을 13주 과정 기록의 숫자로 보여 줍니다. 값마다 근거 능력과 출처, 기준일을 표시했습니다.')}
        <div class="metrics">
{chr(10).join(cards)}
        </div>
      </section>"""


def render_works(data: dict[str, object], draft: bool) -> str:
    cards = []
    for index, item in enumerate(data["works"], start=1):
        links = "".join(
            f'<a href="{safe_href(link["href"])}">{esc(link["label"])}</a>'
            for link in item.get("links") or []
        )
        visual = item.get("visual")
        if visual:
            visual_class = " has-image"
            visual_accessibility = ""
            # 좁은 칸에서 잘릴 때 글자가 시작하는 쪽을 남기도록 그림마다 초점을 정할 수 있다.
            # 가로로 긴 차트처럼 잘리면 안 되는 그림은 fit: contain으로 칸 안에 통째로 넣는다.
            styles = []
            if visual.get("fit"):
                styles.append(f"object-fit: {esc(visual['fit'])}")
            if visual.get("focus"):
                styles.append(f"object-position: {esc(visual['focus'])}")
            focus = f' style="{"; ".join(styles)}"' if styles else ""
            visual_media = (
                f'<img src="{safe_href(visual["src"])}" alt="{esc(visual["alt"])}" '
                f'width="{esc(visual["width"])}" height="{esc(visual["height"])}"{focus} '
                'loading="lazy" decoding="async">'
            )
        else:
            visual_class = ""
            visual_accessibility = ' aria-hidden="true"'
            visual_media = ""
        period = item.get("period")
        if item.get("status") == "planned":
            period = f"예정 · {value_or_todo(item.get('plannedDate'), draft, '예정일 확정 필요')}"
        pending = " pending" if item.get("status") == "planned" else " published"
        decision_html = ""
        if item.get("keyDecision"):
            decision_html = f'<p class="work-decision"><span class="mono">핵심 판단</span>{esc(item["keyDecision"])}</p>'
        related_html = ""
        related = item.get("related")
        if related:
            related_html = f'<p class="work-related"><a href="{safe_href(related["href"])}">{esc(related["label"])} ↕</a></p>'
        case_study = item.get("caseStudy") or {}
        case_html = ""
        if case_study:
            steps = (
                ("01", "문제", case_study.get("problem")),
                ("02", "판단", case_study.get("decision")),
                ("03", "구현", case_study.get("implementation")),
                ("04", "검증", case_study.get("validation")),
            )
            step_html = []
            for step_number, label, value in steps:
                step_html.append(
                    f'''                <section class="case-step">
                  <span class="case-step-index mono">{step_number}</span>
                  <h4>{esc(label)}</h4>
                  <p>{value_or_todo(value, draft, f'{label} 확정 필요')}</p>
                </section>'''
                )
            case_html = f'''            <details class="work-case">
              <summary>
                <span><span class="case-label">사례 노트</span><span class="case-summary-open">문제부터 검증까지 보기</span><span class="case-summary-close">접기</span></span>
                <span class="case-icon" aria-hidden="true"></span>
              </summary>
              <div class="case-grid">
{chr(10).join(step_html)}
              </div>
            </details>'''
        cards.append(
            f"""          <article id="work-{esc(item['id'])}" class="work{pending} reveal">
            <div class="work-visual{visual_class}"{visual_accessibility}>
              {visual_media}
              <span class="work-number">0{index}</span>
            </div>
            <div class="work-copy">
              <span class="mono muted work-kind">{esc(item['kind'])} · {period if '<span' in str(period) else esc(period)}</span>
              <h3 class="work-title">{esc(item['title'])}</h3>
              <p class="work-desc">{esc(item['summary'])}</p>
              {decision_html}
              {related_html}
              <p class="links">{links}</p>
            </div>
{case_html}
          </article>"""
        )
    return f"""      <section id="work">
{section_head('대표작')}
        <div class="works">
{chr(10).join(cards)}
        </div>
      </section>"""


def render_experience(data: dict[str, object], draft: bool) -> str:
    entries = []
    work_ids = {str(work["id"]) for work in data.get("works") or [] if work.get("status") == "published"}
    for index, item in enumerate(data["experience"], start=1):
        links = "".join(
            f'<a href="{safe_href(link["href"])}">{esc(link["label"])}</a>'
            for link in item.get("links") or []
        )

        gallery_items = []
        for image in item.get("gallery") or []:
            gallery_items.append(
                f'''            <figure class="gallery-item">
              <img src="{safe_href(image['src'])}" alt="{esc(image['alt'])}" width="{esc(image['width'])}" height="{esc(image['height'])}" loading="lazy" decoding="async">
              <figcaption>{esc(image['label'])}</figcaption>
            </figure>'''
            )
        gallery = ""
        if gallery_items:
            gallery = f'''          <div class="project-gallery" aria-label="{esc(item['title'])} 화면">
{chr(10).join(gallery_items)}
          </div>'''
        tech = " · ".join(item.get("technologies") or [])
        work_id = item.get("workId")
        if work_id and str(work_id) in work_ids:
            # 대표작에 사례 노트가 이미 있으므로, 경력에는 화면과 결과 한 줄, 대표작 링크만 둔다.
            # 상황·행동·결과 전체는 경력기술서 문서에 그대로 있다.
            entries.append(
                f"""        <article id="experience-{esc(item['id'])}" class="exp exp-compact reveal">
          <span class="exp-index mono" aria-hidden="true">0{index}</span>
          <div class="exp-meta">
            <span class="mono muted">{value_or_todo(item.get('period'), draft, '기간 확정 필요')}</span>
            <span class="spacer"></span>
            <span class="ability">{esc(item['ability'])}</span>
          </div>
          <h3 class="exp-title">{esc(item['title'])}</h3>
          <p class="exp-role">{esc(item.get('role') or '')}</p>
{gallery}
          <p class="exp-result">{esc(item.get('result') or '')}</p>
          <p class="exp-foot"><span class="mono muted">{esc(tech)}</span><span class="links"><a href="#work-{esc(work_id)}">대표작에서 자세히 보기 ↑</a>{links}</span></p>
        </article>"""
            )
            continue
        entries.append(
            f"""        <article id="experience-{esc(item['id'])}" class="exp reveal">
          <span class="exp-index mono" aria-hidden="true">0{index}</span>
          <div class="exp-meta">
            <span class="mono muted">{value_or_todo(item.get('period'), draft, '기간 확정 필요')}</span>
            <span class="spacer"></span>
            <span class="ability">{esc(item['ability'])}</span>
          </div>
          <h3 class="exp-title">{value_or_todo(item.get('title'), draft, '세 번째 경력 항목 선택 필요')}</h3>
          <p class="exp-role">{value_or_todo(item.get('role'), draft, '역할 확정 필요')}</p>
{gallery}
          <dl class="star">
            <dt>상황</dt><dd>{value_or_todo(item.get('situation'), draft, '상황 확정 필요')}</dd>
            <dt>행동</dt><dd>{value_or_todo(item.get('action'), draft, '행동 확정 필요')}</dd>
            <dt>결과</dt><dd>{value_or_todo(item.get('result'), draft, '결과 확정 필요')}</dd>
          </dl>
          <p class="exp-foot"><span class="mono muted">{value_or_todo(tech, draft, '기술 확정 필요')}</span><span class="links">{links}</span></p>
        </article>"""
        )
    return f"""      <section id="experience">
{section_head('경력과 과제', '과제마다 능력과 상황, 행동, 결과를 같은 순서로 적었습니다. 대표작에 있는 작업은 화면과 결과 한 줄만 두었습니다.')}
{chr(10).join(entries)}
      </section>"""


def render_documents(data: dict[str, object], output: Path, draft: bool) -> str:
    if not draft:
        for _, href, _ in ROLE_RESUMES:
            if not (output.parent / href).is_file():
                raise ValueError(f"직무별 이력서 파일이 없습니다: {href}")
    links = []
    for item in data["documents"]:
        # 워드가 없는 사람도 볼 수 있도록 같은 문서를 DOCX와 PDF로 함께 둔다.
        # 웹에서 바로 읽는 쪽을 먼저, 내려받는 PDF·DOCX를 뒤에 둔다.
        formats = []
        if item.get("webHref"):
            formats.append(("웹에서 보기" if item.get("lang") != "en" else "Read online", item["webHref"]))
        if item.get("pdfHref"):
            formats.append(("PDF", item["pdfHref"]))
        formats.append((item["format"], item["href"]))
        missing = [href for _, href in formats if not (output.parent / href).exists()]
        if not missing:
            buttons = "".join(
                f'<a href="{safe_href(href)}">{esc(label)}</a>' for label, href in formats
            )
            lang = f' lang="{esc(item["lang"])}"' if item.get("lang") else ""
            label = "종합 이력서" if item["label"] == "이력서" else item["label"]
            link = (
                f'<div class="doc-card"{lang}><span class="doc-name">{esc(label)}</span>'
                f'<span class="doc-formats">{buttons}</span></div>'
            )
        elif draft:
            link = f'<div class="document-pending"><span>{esc(item["label"])}</span><span class="fmt todo" data-draft="true">파일 생성 전</span></div>'
        else:
            raise ValueError(f"문서 파일이 없습니다: {', '.join(missing)}")
        links.append(link)

    return f"""      <section id="documents">
{section_head('문서', '직무별 이력서는 웹에서 바로 볼 수 있습니다. 종합 이력서, 자기소개서, 경력기술서는 PDF와 DOCX로도 제공합니다.')}
        {render_resume_choices()}
        <div class="doc-list">{''.join(links)}</div>
      </section>

      <footer id="contact" class="contact">
        <p class="name">{esc(data['profile']['name'])}</p>
        {render_cta(data, "footer")}
        <p class="note">숫자 기준일 {esc(data['updatedAt'])}</p>
      </footer>"""


def build(data_path: Path, output: Path, template_path: Path, draft: bool) -> None:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    if data.get("draft") and not draft:
        raise ValueError("approved.json이 draft 상태입니다. 최종 빌드를 중단합니다.")
    template = template_path.read_text(encoding="utf-8")
    repo = template_path.parents[2]
    asset_hash = hashlib.sha256()
    for asset in (repo / "docs" / "styles.css", repo / "docs" / "app.js"):
        # Windows 작업 폴더는 줄 끝이 CRLF일 수 있다. 커밋된 내용(LF)과 같은 값이 나오게 맞춘다.
        asset_hash.update(asset.read_bytes().replace(b"\r\n", b"\n"))
    asset_version = asset_hash.hexdigest()[:12]
    banner = ""
    if draft:
        banner = '  <p class="draft-banner" role="status">작업 중인 미리보기입니다. 노란 표시는 본인 확인이 필요합니다.</p>'
    main = "\n\n".join(
        (
            render_works(data, draft),
            render_story(data, draft),
            render_numbers(data, draft),
            render_experience(data, draft),
            render_documents(data, output, draft),
        )
    )
    replacements = {
        "{{TITLE}}": esc(f"{data['profile']['name']} 자기소개"),
        "{{DESCRIPTION}}": esc(f"{data['profile']['name']}의 이야기와 기록, 대표작, 경력, 문서"),
        # 공유 그림(og-card.png)과 같은 글을 대체 텍스트로 쓴다. 그림은 device/build_og_image.py가 같은 값으로 만든다.
        "{{OG_ALT}}": esc(f"{data['profile']['name']} · {data['profile']['role']} · {data['profile']['tagline']}"),
        "{{ASSET_VERSION}}": asset_version,
        "{{DRAFT_BANNER}}": banner,
        "{{SIDEBAR}}": render_sidebar(data, draft),
        "{{MAIN}}": main,
        "{{SECTION_RAIL}}": render_entrances("rail"),
    }
    for token, replacement in replacements.items():
        template = template.replace(token, replacement)
    output.parent.mkdir(parents=True, exist_ok=True)
    clean = "\n".join(line.rstrip() for line in template.splitlines()).rstrip() + "\n"
    output.write_text(clean, encoding="utf-8", newline="\n")


def main() -> int:
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--content", type=Path, default=base.parent / "content" / "approved.json")
    parser.add_argument("--output", type=Path, default=base.parent / "docs" / "index.html")
    parser.add_argument("--template", type=Path, default=base / "templates" / "page.html.tpl")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    try:
        build(args.content.resolve(), args.output.resolve(), args.template.resolve(), args.draft)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
