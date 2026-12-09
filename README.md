# 겜달력

신작 출시 · CBT/OBT 테스트 · 쿠폰 · 스팀 세일 일정을 한곳에 모은 게임 달력.
사이트: https://gamdalryeok.gamdal.workers.dev

## 파일
- `data/games.json` — 게임 목록과 공식 링크
- `data/events.json` — 일정과 쿠폰 데이터 (출처·검증 단계 포함)
- `src/template.html` — 화면 원본 (코드는 여기서 고친다)
- `build.py` — 템플릿 + 데이터로 경로별 페이지(`/`, `/game/<id>/` …), `sitemap.xml`, `robots.txt`, 공유 이미지 생성
- 루트의 `index.html`, `game/`, `games/` 등은 **생성 결과물**이라 직접 고치지 않는다

## 데이터를 바꾼 뒤
```
python3 build.py   # 마지막 확인 시각(KST)도 자동으로 들어감
git add -A && git commit && git push   # main에 푸시하면 Cloudflare가 1분 안에 배포
```

모든 시간은 한국 시간(KST) 기준입니다.
