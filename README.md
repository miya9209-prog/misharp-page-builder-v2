# MISHARP PAGE BUILDER

상품 스펙 문서와 디테일컷으로 미샵 상세페이지 원고를 작성하는 Streamlit 앱입니다.

- 입력은 HWP, HWPX, DOCX, TXT를 지원합니다. 권장 형식은 ‘상품명: 상품 이름’ 아래에 ‘소재:’, ‘실측:’, ‘제조국:’ 등을 배치하는 방식입니다.
- 여러 상품을 한 문서에 적는 경우 각각의 첫 줄에 ‘상품명:’을 적어 주세요. 앱에서 한 상품을 선택하고 그 상품의 사진을 따로 올립니다.
- 상품 정보를 확인한 뒤 네이밍 또는 상세 원고를 생성할 수 있습니다. 결과 영역을 직접 수정하면 HWPX, TXT, Word DOCX 다운로드에 반영됩니다.
- 기존 미샵 HTML 소스와 사이즈 팁 형식을 사용합니다. 출력 포맷은 한글 HWPX, TXT, DOCX입니다.
- AI 호출 없이 ‘테스트 상품 사용’으로 화면과 다운로드를 확인할 수 있습니다.

## 실행

```sh
pip install -r requirements.txt
streamlit run app.py
```

Streamlit Community Cloud에서 앱 시작 파일로 `app.py`를 지정합니다. 실사용 시 Secrets에 `OPENAI_API_KEY`를 설정합니다.
