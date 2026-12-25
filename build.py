"""Control First (control.securenomad.kr) — ISMS-P ↔ ISO/IEC 27001:2022 통제 매핑 + 국내 법령 카드.

표준 라이브러리만 쓴다. data/*.json을 읽어 dist/ 아래 정적 페이지 한 장을 만든다.
    python3 -m unittest && python3 build.py    # 로컬: docs/ 생성 (배포는 GitHub Actions)
"""
import html
import os
import json
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# GitHub Actions(.github/workflows/deploy.yml)에서는 dist/에 만들어 배포한다. 로컬에서는 docs/에 만들어 미리 본다.
DIST = ROOT / ("dist" if os.environ.get("GITHUB_ACTIONS") else "docs")
KST = timezone(timedelta(hours=9))
URL = "https://control.securenomad.kr/"
DRAFT = False  # 검토가 끝나면 False: 검색 노출 허용, 초안 띠 제거

e = lambda s: html.escape(str(s), quote=True)
anchor = lambda s: s.replace("§", "c").replace(".", "-")   # §5.1 → c5-1, A.8.5 → A-8-5, 2.5.3 → 2-5-3


def load():
    isms = json.loads((ROOT / "data/isms-p.json").read_text("utf-8"))
    iso = json.loads((ROOT / "data/iso27001.json").read_text("utf-8"))
    mp = json.loads((ROOT / "data/mapping.json").read_text("utf-8"))
    mp["lawdb"] = json.loads((ROOT / "data/laws.json").read_text("utf-8"))
    return isms, iso, mp


def check(isms, iso, mp):
    """빠진 항목이나 없는 통제를 가리키는 매핑이 있으면 빌드를 멈춘다."""
    items = [i for g in isms["groups"] for a in g["areas"] for i in a["items"]]
    ids = {c["id"] for c in iso["clauses"]} | {a["id"] for a in iso["annex"]}
    errors = [f"{i['id']} 매핑 없음" for i in items if i["id"] not in mp["map"]]
    errors += [f"{k} → {r} 은(는) 없는 통제" for k, v in mp["map"].items() for r in v["refs"] if r not in ids]
    # 법령 카드: 조문이 가리키는 ISMS-P 항목·ISO 통제·연관 법령이 실제로 있는지
    law = mp["lawdb"]
    lids = {x["id"] for x in law["laws"]}
    groups = {g["id"] for g in law["groups"]}
    item_ids = {i["id"] for i in items}
    for x in law["laws"]:
        if x["group"] not in groups:
            errors.append(f'법령 {x["id"]}: 없는 묶음 {x["group"]}')
        if not x["url"].startswith("https://"):
            errors.append(f'법령 {x["id"]}: 주소가 https가 아님')
        errors += [f'법령 {x["id"]} → 없는 연관 법령 {r}' for r in x["related"] if r not in lids or r == x["id"]]
        for a in x["articles"]:
            errors += [f'법령 {x["id"]} {a["no"]} → 없는 ISMS-P 항목 {r}' for r in a["isms"] if r not in item_ids]
            errors += [f'법령 {x["id"]} {a["no"]} → 없는 ISO 통제 {r}' for r in a["iso"] if r not in ids]
    if len(lids) != len(law["laws"]):
        errors.append("법령 id 중복")
    if len(items) != 101 or len(iso["annex"]) != 93:
        errors.append(f"항목 수가 다름: ISMS-P {len(items)}개, 부속서 A {len(iso['annex'])}개")
    if errors:
        raise SystemExit("매핑 오류\n- " + "\n- ".join(errors))
    return items


FLAG = {"kr": ("국내 특화", "ISO에 직접 대응하는 통제가 없거나 국내 법이 더 구체적입니다."),
        "partial": ("부분 대응", "ISO 통제가 요구의 일부만 다룹니다.")}


def chip(ref, names, target):
    return f'<a class="chip" href="#{target}-{anchor(ref)}"><b>{e(ref)}</b>{e(names[ref])}</a>'


def law_backlinks(mp):
    """ISMS-P 항목 → [(법령 id, 짧은 이름, [조문 번호...])] (법령 카드 순서대로)"""
    back = {}
    for x in mp["lawdb"]["laws"]:
        for a in x["articles"]:
            for r in a["isms"]:
                hit = back.setdefault(r, {}).setdefault(x["id"], (x["short"], []))
                if a["no"] not in hit[1]:
                    hit[1].append(a["no"])
    return {k: [(lid, nm, nos) for lid, (nm, nos) in v.items()] for k, v in back.items()}


def isms_section(isms, iso, mp):
    names = {c["id"]: c["ko"] for c in iso["clauses"]} | {a["id"]: a["ko"] for a in iso["annex"]}
    lawback = law_backlinks(mp)
    out = []
    for g in isms["groups"]:
        areas = []
        for a in g["areas"]:
            rows = []
            for i in a["items"]:
                m = mp["map"][i["id"]]
                flag = f'<span class="flag {m["flag"]}" title="{e(FLAG[m["flag"]][1])}">{FLAG[m["flag"]][0]}</span>' if m["flag"] else ""
                note = f'<p class="note">{e(m["note"])}</p>' if m["note"] else ""
                if m.get("laws"):
                    links = [*m["laws"], mp["guide"]]
                    note += ('<p class="laws"><span>관련 법령·가이드</span>'
                             + "".join(f'<a href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["name"])}</a>' for x in links) + '</p>')
                linked = lawback.get(i["id"], [])
                if linked:
                    note += ('<p class="lawcards"><span>법령 카드</span>'
                             + "".join(f'<a href="#law-{lid}">{e(nm)} <small>{e(", ".join(nos))}</small></a>' for lid, nm, nos in linked) + '</p>')
                key = " ".join([i["id"], i["name"], *m["refs"], *(names[r] for r in m["refs"]), m["note"], *(nm for _, nm, _ in linked)])
                rows.append(f'<li class="row" id="isms-{anchor(i["id"])}" data-flag="{m["flag"]}" data-key="{e(key.lower())}">'
                            f'<div class="what"><span class="id">{e(i["id"])}</span><h4>{e(i["name"])}</h4>{flag}</div>'
                            f'<div class="refs">{"".join(chip(r, names, "iso") for r in m["refs"])}</div>{note}</li>')
            areas.append(f'<section class="area"><h3><span class="id">{e(a["id"])}</span>{e(a["name"])}</h3><ul class="rows">{"".join(rows)}</ul></section>')
        common = mp["common"].get(g["id"])
        common = f'<p class="common">{e(common)}</p>' if common else ""
        out.append(f'<section class="group"><h2><span class="id">{e(g["id"])}</span>{e(g["name"])}</h2>{common}{"".join(areas)}</section>')
    return "".join(out)


def iso_section(isms, iso, mp, items):
    names = {i["id"]: i["name"] for i in items}
    back = {}
    for k, v in mp["map"].items():
        for r in v["refs"]:
            back.setdefault(r, []).append(k)

    def row(c, extra=""):
        refs = back.get(c["id"], [])
        refs_html = "".join(chip(r, names, "isms") for r in refs) or '<span class="none">ISMS-P에 직접 대응하는 항목 없음</span>'
        key = " ".join([c["id"], c["ko"], c["en"], *refs, *(names[r] for r in refs)])
        return (f'<li class="row" id="iso-{anchor(c["id"])}" data-flag="{"" if refs else "gap"}" data-key="{e(key.lower())}">'
                f'<div class="what"><span class="id">{e(c["id"])}</span><h4>{e(c["ko"])}</h4><span class="en">{e(c["en"])}</span></div>'
                f'<div class="refs">{refs_html}</div>{extra}</li>')

    parts = [f'<section class="area"><h3>본문 요구사항 (4~10장)</h3><p class="common">관리체계 운영(1.x) 항목은 부속서 A보다 본문 조항과 짝이 맞습니다.</p><ul class="rows">{"".join(row(c) for c in iso["clauses"])}</ul></section>']
    for t, label in iso["themes"].items():
        rows = "".join(row(a) for a in iso["annex"] if a["theme"] == t)
        parts.append(f'<section class="area"><h3><span class="id">A.{t}</span>{e(label)}</h3><ul class="rows">{rows}</ul></section>')
    return f'<section class="group">{"".join(parts)}</section>', [c["id"] for c in iso["clauses"] + iso["annex"] if c["id"] not in back]


def law_section(isms, iso, mp, items):
    law = mp["lawdb"]
    inames = {i["id"]: i["name"] for i in items}
    onames = {c["id"]: c["ko"] for c in iso["clauses"]} | {a["id"]: a["ko"] for a in iso["annex"]}
    byid = {x["id"]: x for x in law["laws"]}
    parts = []
    for g in law["groups"]:
        rows = []
        for x in (x for x in law["laws"] if x["group"] == g["id"]):
            arts = []
            for a in x["articles"]:
                no = e(a["no"])
                if x.get("base") and a["no"].startswith("제"):
                    no = f'<a href="{e(x["base"] + a["no"])}" target="_blank" rel="noopener">{no}</a>'
                chips = "".join(chip(r, inames, "isms") for r in a["isms"]) + "".join(chip(r, onames, "iso") for r in a["iso"])
                arts.append(f'<li><div class="art"><b>{no}</b><span>{e(a["title"])}</span></div><div class="refs">{chips}</div></li>')
            recent = "".join(f'<li><b>{e(r["date"])}</b>{e(r["text"])}</li>' for r in x["recent"])
            recent = f'<h5>최근 변경</h5><ul class="recent">{recent}</ul>' if recent else ""
            rel = "".join(f'<a class="chip law" href="#law-{r}">{e(byid[r]["short"])}</a>' for r in x["related"])
            key = " ".join([x["name"], x["short"], x["owner"], x["kind"], x["summary"], *(a["no"] + " " + a["title"] for a in x["articles"]),
                            *(r for a in x["articles"] for r in a["isms"] + a["iso"])])
            rows.append(f'<li class="row lawcard" id="law-{x["id"]}" data-flag="law" data-key="{e(key.lower())}">'
                        f'<div class="what"><span class="kind">{e(x["kind"])}</span><h4>{e(x["name"])}</h4>'
                        f'<span class="owner">{e(x["owner"])} · <a href="{e(x["url"])}" target="_blank" rel="noopener">원문 보기</a></span></div>'
                        f'<div class="refs"><span class="rel">연관</span>{rel}</div>'
                        f'<div class="body"><p class="sum">{e(x["summary"])}</p><p class="applies"><b>적용 대상</b>{e(x["applies"])}</p>{recent}'
                        f'<h5>주요 조문과 연결</h5><ul class="arts">{"".join(arts)}</ul></div></li>')
        parts.append(f'<section class="area"><h3>{e(g["name"])}</h3><ul class="rows">{"".join(rows)}</ul></section>')
    lead = (f'<p class="common">조문마다 요구 내용이 겹치는 ISMS-P 항목과 ISO 27001 통제를 붙였습니다. 칩을 누르면 해당 항목으로, 조문 번호를 누르면 법제처 원문으로 갑니다. '
            f'ISMS-P 1.4.1(법적 요구사항 준수 검토)은 모든 법령에 공통으로 해당합니다. {e(law["note"])} (기준일 {e(law["asOf"])})</p>')
    return f'<section class="group">{lead}{"".join(parts)}</section>'


THEME = ('<button class="theme" type="button" aria-label="어둡게 보기" title="어둡게 보기">'
         '<svg class="sun" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
         '<svg class="moon" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg></button>')


def page(isms, iso, mp, items):
    today = datetime.now(KST).date()
    isms_html = isms_section(isms, iso, mp)
    iso_html, gaps = iso_section(isms, iso, mp, items)
    law_html = law_section(isms, iso, mp, items)
    nlaw = len(mp["lawdb"]["laws"])
    kr = sum(1 for v in mp["map"].values() if v["flag"] == "kr")
    partial = sum(1 for v in mp["map"].values() if v["flag"] == "partial")
    robots = '<meta name="robots" content="noindex, nofollow">' if DRAFT else ""
    draft = ('<div class="draft"><div class="wrap"><b>초안 · 검토 중</b> SecureNomad가 정리한 참고용 매핑입니다. '
             '공식 매핑이 아니며, 인증 심사 판단은 각 기준 원문을 따르세요.</div></div>') if DRAFT else ""
    desc = "ISMS-P 인증기준 101개 항목과 ISO/IEC 27001:2022 통제, 개인정보·클라우드·AI·금융 등 국내 법령을 서로 연결해 찾아보는 표"
    return f'''<!doctype html>
<html lang="ko" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'">
<title>Control First | ISMS-P ↔ ISO 27001 통제 매핑과 관련 법령</title>
<meta name="description" content="{e(desc)}">
{robots}
<link rel="canonical" href="{URL}">
<link rel="icon" href="img/favicon.ico">
<link rel="preload" href="fonts/sn-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css">
<script src="site.js" defer></script>
</head>
<body>
<header class="top"><div class="bar">
<div class="brand"><a class="home" href="https://securenomad.kr/" aria-label="SecureNomad 대문" title="SecureNomad 대문으로 이동"><img src="img/logo.svg" alt="" width="32" height="32"><span>SecureNomad</span></a><span class="sep">/</span><a class="site" href="./">Control First</a></div>
<nav class="own" aria-label="Control First"><a href="#isms">ISMS-P → ISO</a><a href="#iso">ISO → ISMS-P</a><a href="#laws">법령</a><a href="#about">안내</a></nav>
<nav class="sn-sites" aria-label="SecureNomad 사이트"><a href="https://news.securenomad.kr/">News</a><a href="https://patch.securenomad.kr/">Patch First</a><a href="./" aria-current="page">Control</a><a href="https://wiki.securenomad.kr/">Wiki</a></nav>
{THEME}
</div></header>
{draft}
<main class="wrap">
<section class="intro">
<p class="kicker">SecureNomad Control First</p>
<h1>ISMS-P ↔ ISO 27001 통제 매핑</h1>
<p class="desc">ISMS-P 인증기준 항목마다 대응하는 ISO/IEC 27001:2022 조항과 부속서 A 통제를 붙였습니다. 반대로 ISO 통제에서 ISMS-P 항목을 찾을 수도 있습니다. 개인정보·클라우드·AI·금융·공공 분야 법령도 조문 단위로 같은 항목에 이어 두어, 인증 항목이 어떤 법 의무에서 나왔는지 함께 볼 수 있습니다.</p>
<ul class="stats">
<li><b>101</b>ISMS-P 항목</li>
<li><b>93</b>ISO 부속서 A 통제</li>
<li><b>{kr}</b>국내 특화 항목</li>
<li><b>{len(gaps)}</b>ISMS-P에 직접 대응 없는 ISO 요구사항</li>
<li><b>{nlaw}</b>연결한 법령·기준</li>
</ul>
</section>
<div class="tools" role="search">
<input id="q" type="search" placeholder="번호·이름으로 찾기 (예: 2.5.3, 로그, 망 분리, AI)" aria-label="통제 찾기" autocomplete="off">
<div class="filters" role="group" aria-label="걸러 보기">
<button type="button" data-f="" aria-pressed="true">전체</button>
<button type="button" data-f="kr" aria-pressed="false">국내 특화 {kr}</button>
<button type="button" data-f="partial" aria-pressed="false">부분 대응 {partial}</button>
<button type="button" data-f="gap" aria-pressed="false">ISO에만 있음 {len(gaps)}</button>
<button type="button" data-f="law" aria-pressed="false">법령 {nlaw}</button>
</div>
<p class="count" aria-live="polite"></p>
</div>
<section id="isms" class="view"><h2 class="view-title">ISMS-P 항목 → ISO 27001</h2>{isms_html}</section>
<section id="iso" class="view"><h2 class="view-title">ISO 27001 → ISMS-P 항목</h2>{iso_html}</section>
<section id="laws" class="view"><h2 class="view-title">관련 법령 · 기준</h2>{law_html}</section>
<section id="about" class="about">
<h2>안내</h2>
<ul>
<li><b>기준 버전</b>ISMS-P 인증기준 {e(isms["version"])}, ISO/IEC 27001:2022 (본문 4~10장, 부속서 A 93개 통제).</li>
<li><b>매핑 방식</b>항목의 요구 내용이 겹치는 통제를 붙였습니다. 한 항목이 여러 통제와, 한 통제가 여러 항목과 이어질 수 있습니다. "국내 특화"는 ISO에 직접 대응이 없거나 국내 법이 더 구체적인 항목, "부분 대응"은 ISO 통제가 요구의 일부만 다루는 항목입니다.</li>
<li><b>이름 표기</b>ISO 통제의 한국어 이름은 SecureNomad가 붙인 짧은 이름이며 표준 원문 번역이 아닙니다. 원문은 ISO/IEC 27001:2022 표준을, ISMS-P 세부 내용은 한국인터넷진흥원 ISMS-P 인증기준 안내서를 확인하세요.</li>
<li><b>법령 카드</b>국내 법령·고시·지침 {nlaw - 3}개와 클라우드·AI 국제 표준 3개를 정리했습니다. 요약과 조문 설명은 SecureNomad가 직접 쓴 것이며 법률 자문이 아닙니다. 기준일은 {e(mp["lawdb"]["asOf"])}이고, 법령이 바뀌면 함께 고칩니다.</li>
<li><b>앞으로</b>정부가 2026년 4월 발표한 ISMS·ISMS-P 제도 개선안의 "강화 인증" 기준(약 20개 추가)과 CSAP의 ISMS 통합 기준은 확정 기준이 공개되면 반영합니다. 이후 NIST CSF 2.0 등 다른 기준도 연결할 계획입니다.</li>
<li><b>참고용</b>SecureNomad가 정리한 매핑이며 공식 대응표가 아닙니다. 인증 심사 판단은 각 기준 원문과 관련 법령을 따르세요.</li>
<li><b>상태</b>{"초안 · 검토 중" if DRAFT else "검토 완료"} · 마지막 생성 {today}</li>
</ul>
</section>
</main>
<footer><div class="wrap"><p>SecureNomad</p><a href="https://securenomad.kr/">securenomad.kr</a></div></footer>
</body>
</html>
'''


def main():
    isms, iso, mp = load()
    items = check(isms, iso, mp)
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(ROOT / "static", DIST)
    (DIST / "index.html").write_text(page(isms, iso, mp, items), "utf-8")
    (DIST / "CNAME").write_text("control.securenomad.kr\n", "utf-8")
    if not DRAFT:
        (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                          f'<url><loc>{URL}</loc><lastmod>{datetime.now(KST).date()}</lastmod></url></urlset>\n', "utf-8")
    (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if DRAFT else f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n", "utf-8")
    (DIST / ".nojekyll").write_text("", "utf-8")
    print(f"{DIST.name} 완성: ISMS-P {len(items)}개, 부속서 A {len(iso['annex'])}개")


if __name__ == "__main__":
    main()
