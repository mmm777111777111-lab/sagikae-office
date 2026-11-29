# 🔔 고정 엔딩 CTA 템플릿 (모든 쇼츠 공통)

**모든 쇼츠 마지막에 이 엔딩을 꼭 넣습니다.** (2026-11-29 결혼식 축의금 쇼츠에서 확정)

| 시점 (엔딩 0초 기준) | 화면 | 효과음 |
| --- | --- | --- |
| 0.00 | 흰 플래시 + **"다음 썰은 / 더 미쳤습니다"** 펀치 줌·흔들림, 상단 `시간도둑 POV · 매주 실화 업로드` | 쿵(boom) 크게, 직전 -0.85초부터 휙(whoosh) |
| 0.45 | 빨간 **🔔 구독하기** 버튼 튀어나옴 + 맥박 | — |
| 1.45 | 손가락 탭 → **✓ 구독중** + "알림 설정 완료!" | 딸깍(click), 0.15초 뒤 띵(ding) |
| 1.90 | 노란 **♥ 좋아요** 버튼 등장 | — |
| 2.35 | 손가락 탭 → **♥ 좋아요 +1**, "+1" 떠오름 | 딸깍(click) |
| 2.85 | **"여러분이라면 손절 vs 복수? / 댓글로 알려주세요!"** 아래서 슬라이드 | 휙(whoosh, 피크 2.85초) |
| 4.20 ~ 끝 | **"다음 실화 놓치지 마세요"** + 빨간 테두리 깜빡임 | 쿵 작게 |

길이 **5.93초**, 1080×1920, 30fps. 배경은 본편 마지막 장면을 이어서 흐리게(블러 14) + 어둡게(32%) 깝니다.

## 파일

- `cta_ending.py`: 렌더 스크립트. 문구는 옵션으로 바꿀 수 있어요. 기본값이 확정본입니다.
- `cta_ending_sample.mp4`: 확정본 미리보기입니다(무음).
- `cta_ending_overlay_alpha.webm`: 투명 배경 오버레이(VP9 알파)입니다. 프리미어, 다빈치, 파이널컷, 브라우저에서 쓸 수 있어요.
- `cta_ending_overlay_greenscreen.mp4`: 초록 배경 버전입니다. **캡컷**에서 "크로마키"로 초록을 빼면 돼요.
- `fonts/`: Noto Sans KR Black/Bold 폰트(OFL 라이선스)입니다.

## 쓰는 법

```bash
# 본편 마지막 장면을 배경으로 이어서 렌더 (배경 영상의 4.5초 지점부터)
python3 cta_ending.py --bg 마지막장면.mp4 --bg-start 4.5 --out cta.mp4

# 썰 내용에 맞게 댓글 질문만 바꾸기
python3 cta_ending.py --bg bg.mp4 --out cta.mp4 --comment "여러분이라면\n{r:참는다} vs {y:터뜨린다}?"

# 투명 오버레이로 뽑기 (ProRes 4444 .mov — 용량 큼)
python3 cta_ending.py --out cta_alpha.mov --alpha
```

문구에서 `{y:...}`는 노란색, `{r:...}`는 빨간색 강조입니다.

## 효과음 주의

효과음(Epidemic Sound, Higgsfield 경유)은 **영상마다 새로 받아야 해요.** 라이선스가 영상 1개당 다운로드 1회 기준이라, 이 폴더에는 넣지 않았어요.
Higgsfield `search_sound_effects`에서 아래 검색어로 찾아서, 위 표의 타이밍에 깔면 됩니다.

- boom: "cinematic impact boom hit"
- whoosh: "fast whoosh swoosh transition"
- click: "mouse click button" (첫 클릭 0.12초만 쓰기)
- ding: "notification bell ding" (1.6초로 자르고 페이드아웃)
