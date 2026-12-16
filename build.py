#!/usr/bin/env python3
"""겜달력 정적 페이지 생성기.

src/template.html + data/*.json 을 읽어서
- 경로별 HTML(/, /calendar/, /games/, /game/<id>/, /steam/, /about/, /report/, /thanks/, 404.html)
- sitemap.xml, robots.txt
- og.png, favicon.svg, apple-touch-icon.png (없을 때만)
을 만든다. 데이터를 바꾼 뒤에는 항상 `python3 build.py` 를 실행하고 결과 파일까지 커밋한다.
각 HTML에는 검색엔진·공유 미리보기용 제목/설명/OG 태그와, 자바스크립트 없이도 읽히는 요약 본문이 들어간다.
화면은 브라우저에서 자바스크립트가 데이터를 읽어 다시 그린다.
"""
import json, os, html
from datetime import datetime, timedelta, timezone

SITE = "https://gamdalryeok.gamdal.workers.dev"  # 도메인을 바꾸면 여기만 고치면 된다
ROOT = os.path.dirname(os.path.abspath(__file__))
KST = timezone(timedelta(hours=9))
NOW = datetime.now(KST).replace(tzinfo=None)
K = {"coupon": "쿠폰", "release": "신작 출시", "test": "테스트", "steam": "스팀 세일"}
PF = {"m": "모바일", "pc": "PC", "con": "콘솔"}
WD = "월화수목금토일"
e = lambda v: html.escape(str(v if v is not None else ""), quote=True)


def P(s):
    if not s:
        return None
    if "T" in s:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M")
    return datetime.strptime(s, "%Y-%m-%d").replace(hour=23, minute=59)


def fmt(s):
    d = P(s)
    o = f"{d.month}/{d.day}({WD[d.weekday()]})"
    if "T" in s:
        o += d.strftime(" %H:%M")
    if d.year != NOW.year:
        o = f"{d.year}." + o
    return o


def past(x):
    end = P(x.get("e"))
    if end:
        return end < NOW
    if x.get("s") and x["k"] in ("release", "test"):
        return P(x["s"]).date() < NOW.date()
    return False


def when(x):
    s, en = x.get("s"), x.get("e")
    if x["k"] == "coupon":
        return f"{fmt(en)} 마감" if en else ("마감일 미발표" if x.get("eu") else "기한 없음")
    if s and en:
        return f"{fmt(s)} ~ {fmt(en)}"
    if s:
        return fmt(s)
    return "일정 미정"


def li(x, G, link_game=True):
    g = G[x["g"]]
    name = f'<a href="/game/{e(g["id"])}/">{e(g["name"])}</a>' if link_game else e(g["name"])
    code = f' · 코드 <code>{e(x["code"])}</code>' if x.get("code") else ""
    r = f' · {e(x["r"])}' if x.get("r") else ""
    return f'<li>[{K[x["k"]]}] {name} · {e(x["t"])} · {e(when(x))}{code}{r}</li>'


def ul(xs, G, link_game=True):
    return "<ul>" + "".join(li(x, G, link_game) for x in xs) + "</ul>" if xs else "<p>현재 확인된 일정이 없어요.</p>"


def sortkey(x):
    d = P(x.get("e") or x.get("s"))
    return d or datetime(9999, 1, 1)


def head(title, desc, path, noindex=False):
    url = SITE + path
    t = [
        f"<title>{e(title)}</title>",
        f'<meta name="description" content="{e(desc)}">',
        f'<link rel="canonical" href="{e(url)}">',
        '<meta name="robots" content="noindex">' if noindex else "",
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="겜달력">',
        '<meta property="og:locale" content="ko_KR">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{e(url)}">',
        f'<meta property="og:image" content="{SITE}/og.png">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<meta name="theme-color" content="#2b4bff">',
    ]
    return "\n".join(x for x in t if x)


def page(tpl, path, title, desc, body, updated, noindex=False):
    out = tpl.replace("<!--HEAD-->", head(title, desc, path, noindex)).replace("<!--BODY-->", body).replace("__UPDATED__", updated)
    rel = "404.html" if path == "/404" else (path.strip("/") + "/index.html" if path != "/" else "index.html")
    fp = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f:
        f.write(out)
    return rel


def make_images():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return
    fonts = ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"]
    fp = next((f for f in fonts if os.path.exists(f)), None)
    F = lambda n: ImageFont.truetype(fp, n, index=1) if fp else ImageFont.load_default()  # index 1 = KR
    og = os.path.join(ROOT, "og.png")
    if not os.path.exists(og):
        im = Image.new("RGB", (1200, 630), "#2b4bff")
        d = ImageDraw.Draw(im)
        d.text((90, 170), "겜달력", font=F(150), fill="white")
        d.text((96, 380), "게임 쿠폰 · 신작 출시 · 테스트 · 스팀 세일", font=F(48), fill="#dfe5ff")
        d.text((96, 450), "마감 순으로 한눈에, 출처까지", font=F(40), fill="#b9c4ff")
        for i, c in enumerate(["#ff7a5f", "#7b91ff", "#3ad1a0", "#ffc23d"]):
            d.ellipse((1000 + i * 34, 90, 1024 + i * 34, 114), fill=c)
        im.save(og, optimize=True)
    ati = os.path.join(ROOT, "apple-touch-icon.png")
    if not os.path.exists(ati):
        im = Image.new("RGB", (180, 180), "#2b4bff")
        d = ImageDraw.Draw(im)
        f = F(112)
        w = d.textlength("겜", font=f)
        d.text(((180 - w) / 2, 14), "겜", font=f, fill="white")
        im.save(ati, optimize=True)
    fav = os.path.join(ROOT, "favicon.svg")
    if not os.path.exists(fav):
        with open(fav, "w", encoding="utf-8") as fh:
            fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#2b4bff"/>'
                     '<rect x="12" y="16" width="40" height="36" rx="6" fill="#fff"/><rect x="12" y="16" width="40" height="10" rx="5" fill="#ff7a5f"/>'
                     '<rect x="20" y="10" width="5" height="12" rx="2.5" fill="#fff"/><rect x="39" y="10" width="5" height="12" rx="2.5" fill="#fff"/>'
                     '<circle cx="24" cy="38" r="4" fill="#2b4bff"/><circle cx="40" cy="38" r="4" fill="#2b4bff"/></svg>')


def main():
    tpl = open(os.path.join(ROOT, "src/template.html"), encoding="utf-8").read()
    games = json.load(open(os.path.join(ROOT, "data/games.json"), encoding="utf-8"))
    events = json.load(open(os.path.join(ROOT, "data/events.json"), encoding="utf-8"))
    G = {g["id"]: g for g in games}
    E = [x for x in events if x["g"] in G]
    updated = NOW.strftime("%Y-%m-%d %H:%M")
    live = sorted([x for x in E if not past(x)], key=sortkey)
    written = []

    cp = [x for x in live if x["k"] == "coupon"]
    rel = [x for x in live if x["k"] == "release"]
    ts = [x for x in live if x["k"] == "test"]
    home_body = (f'<h1>게임 쿠폰 · 신작 출시 · 테스트 · 스팀 세일 일정</h1><p>마지막 확인 {e(updated)} (KST). 모든 일정에 출처를 붙여요.</p>'
                 f'<h2>쓸 수 있는 쿠폰 ({len(cp)}개)</h2>{ul(cp, G)}<h2>신작 출시</h2>{ul(rel, G)}<h2>테스트 (CBT · OBT)</h2>{ul(ts, G)}'
                 f'<p><a href="/steam/">스팀 세일 일정</a> · <a href="/games/">게임 목록</a> · <a href="/calendar/">달력</a></p>')
    names = " · ".join(list(dict.fromkeys(G[x["g"]]["name"] for x in cp))[:6])  # 게임 이름은 한 번씩만
    written.append(page(tpl, "/", "겜달력 — 게임 쿠폰 · 신작 출시 · 테스트 · 스팀 세일 일정",
                        f"지금 쓸 수 있는 게임 쿠폰 {len(cp)}개와 신작 출시·CBT·스팀 세일 일정을 마감 순으로 정리했어요. {names} 쿠폰 코드와 출처까지 한눈에.",
                        home_body, updated))

    written.append(page(tpl, "/calendar/", "게임 일정 달력 | 겜달력", "게임 쿠폰 마감, 신작 출시일, 테스트 기간, 스팀 세일을 월간 달력으로 확인하세요.",
                        f"<h1>게임 일정 달력</h1>{ul(live, G)}", updated))

    gl = "".join(f'<li><a href="/game/{e(g["id"])}/">{e(g["name"])}</a> · {e(" · ".join(PF[p] for p in g["pf"].split(",")))}</li>' for g in games if g["id"] != "steam")
    written.append(page(tpl, "/games/", "게임 목록 | 겜달력", f"겜달력이 일정을 정리하는 게임 {len(games) - 1}개. 게임별 쿠폰 코드, 출시일, 테스트 일정을 모아 보세요.",
                        f"<h1>게임별로 보기</h1><ul>{gl}</ul>", updated))

    for g in games:
        if g["id"] == "steam":
            continue
        xs = sorted([x for x in E if x["g"] == g["id"]], key=sortkey)
        lv = [x for x in xs if not past(x)]
        gcp = [x for x in lv if x["k"] == "coupon"]
        kinds = []
        if any(x["k"] == "coupon" for x in xs): kinds.append("쿠폰 코드")
        if any(x["k"] == "release" for x in xs): kinds.append("출시일")
        if any(x["k"] == "test" for x in xs): kinds.append("테스트 일정")
        title = f'{g["name"]} {" · ".join(kinds) or "일정"} | 겜달력'
        if gcp:
            desc = f'{g["name"]} 쿠폰 코드 {len(gcp)}개 ({", ".join(x["code"] for x in gcp[:3])}{" 등" if len(gcp) > 3 else ""})와 마감일, 보상, 입력 방법. 출처까지 확인한 최신 정보.'
        else:
            nxt = next((x for x in lv if x["k"] in ("release", "test")), None)
            desc = f'{g["name"]} ' + (f'{K[nxt["k"]]} {when(nxt)} · {nxt["t"]}. ' if nxt else "") + "출시·테스트·쿠폰 일정을 출처와 함께 정리했어요."
        links = ""
        if g.get("home"):
            links += f'<p><a href="{e(g["home"][1])}" rel="noopener">{e(g["home"][0])}</a>'
            if g.get("redeem"):
                links += f' · <a href="{e(g["redeem"])}" rel="noopener">쿠폰 입력 페이지</a>'
            links += "</p>"
        body = (f'<h1>{e(g["name"])}</h1><p>{e(" · ".join(PF[p] for p in g["pf"].split(",")))}{" · " + e(g["pub"]) if g.get("pub") else ""} · {e(g.get("genre", ""))}</p>{links}'
                f'<h2>쓸 수 있는 쿠폰 ({len(gcp)}개)</h2>{ul(gcp, G, False)}<h2>진행 중 · 다가오는 일정</h2>{ul([x for x in lv if x["k"] != "coupon"], G, False)}'
                f'<p><a href="/games/">← 게임 목록</a></p>')
        written.append(page(tpl, f'/game/{g["id"]}/', title, desc, body, updated))

    st = sorted([x for x in E if x["k"] == "steam"], key=lambda x: P(x["s"]))
    nxt = next((x for x in st if P(x["e"]) >= NOW), None)
    sdesc = "스팀 시즌 세일과 테마 페스티벌 일정을 한국 시간으로 정리했어요." + (f' 다음: {nxt["t"]} {when(nxt)}.' if nxt else "")
    written.append(page(tpl, "/steam/", "스팀 세일 일정 (한국 시간) | 겜달력", sdesc,
                        f'<h1>스팀 세일 일정</h1><ul>{"".join(f"<li>{e(x["t"])} · {e(when(x))}</li>" for x in st)}</ul>', updated))
    written.append(page(tpl, "/about/", "정보 출처와 검증 방식 | 겜달력", "겜달력은 공식 공지를 먼저 확인하고, 모든 일정에 출처와 확인 단계(공식 확인·교차 확인·단일 출처)를 표시해요.",
                        "<h1>정보 출처와 검증 방식</h1>", updated))
    written.append(page(tpl, "/report/", "정보 제보 | 겜달력", "새 게임 쿠폰, 바뀐 마감일, 틀린 정보를 겜달력에 알려주세요.", "<h1>정보 제보</h1>", updated))
    written.append(page(tpl, "/contact/", "문의 · 제휴 · 정정 요청 | 겜달력", "겜달력 정보 정정·삭제 요청, 게임사 공식 정보 제공, 제휴·광고·협업 문의는 rpaekffur1@gmail.com 으로 연락해 주세요.",
                        "<h1>문의하기</h1><p>정보 정정·삭제 요청, 공식 일정·쿠폰 정보 제공, 제휴·광고·협업 문의: rpaekffur1 [at] gmail.com</p>", updated))
    written.append(page(tpl, "/thanks/", "제보 완료 | 겜달력", "제보가 전송됐어요.", "<h1>제보가 전송됐어요</h1>", updated, noindex=True))
    written.append(page(tpl, "/404", "페이지를 찾을 수 없어요 | 겜달력", "없는 페이지예요.", '<h1>페이지를 찾을 수 없어요</h1><p><a href="/">홈으로</a></p>', updated, noindex=True))

    urls = ["/", "/calendar/", "/games/", "/steam/", "/about/", "/report/", "/contact/"] + [f'/game/{g["id"]}/' for g in games if g["id"] != "steam"]
    today = NOW.strftime("%Y-%m-%d")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            f.write(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nDisallow: /thanks/\n\nSitemap: {SITE}/sitemap.xml\n")
    make_images()
    print(f"built {len(written)} pages · {len(urls)} urls in sitemap · updated {updated} KST")


if __name__ == "__main__":
    main()
