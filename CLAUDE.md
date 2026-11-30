# 사기캐 비서실: 작업 규칙

## 쇼츠 영상 제작

- **모든 쇼츠 마지막에는 고정 엔딩 CTA를 반드시 넣는다.** 템플릿은 `shorts-output/templates/cta_ending/`에 있다.
  - 엔딩 흐름: "다음 썰은 더 미쳤습니다" → 구독하기 탭(구독중 ✓) → 좋아요 탭(+1) → "여러분이라면 ○○ vs ○○? 댓글로 알려주세요!" → "다음 실화 놓치지 마세요" + 빨간 테두리
  - 렌더: `python3 shorts-output/templates/cta_ending/cta_ending.py --bg <마지막 장면> --out cta.mp4`
  - 효과음 타이밍은 같은 폴더의 `README.md`를 따른다. 효과음은 영상마다 새로 받는다.
  - 댓글 질문(`--comment`)만 썰 내용에 맞게 바꾸고, 나머지 문구와 연출은 그대로 둔다.
