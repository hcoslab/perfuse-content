# perfuse-content

펄퓨즈 SNS 콘텐츠 자동 게시용 저장소입니다.

- `queue/queue.json`: 올릴 콘텐츠와 시간(한국 시간) 목록
- `media/`: 쇼츠·릴스 영상
- `scripts/post_due.py`: 시간이 된 콘텐츠를 올리는 프로그램
- `.github/workflows/post.yml`: 매시 7분에 위 프로그램을 실행

계정 토큰은 저장소 설정의 Secrets에만 보관합니다. 이 저장소에 토큰을 올리지 마세요.
