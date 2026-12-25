# Control First

control.securenomad.kr — ISMS-P 인증기준 101개 항목과 ISO/IEC 27001:2022(본문 4~10장, 부속서 A 93개 통제)를 서로 연결해 찾아보는 표. 개인정보·클라우드·AI·금융·공공 분야 법령 카드도 조문 단위로 같은 항목에 연결한다. SecureNomad의 관리적 보안 축.

```
python3 -m unittest    # 매핑 검사
python3 build.py       # dist/ 생성 (표준 라이브러리만 사용)
```

배포: main에 푸시하면 GitHub Actions(`.github/workflows/deploy.yml`)가 검사·생성·배포한다(Pages Source = GitHub Actions). 로컬에서도 `build.py`는 `dist/`에 만든다(`.gitignore`). 예전 배포 방식의 `docs/`는 2026-12-25부터 쓰지 않는다.

## 데이터
| 파일 | 내용 |
|---|---|
| `data/isms-p.json` | ISMS-P 인증기준 (2023.10.31 개정 기준) 분류·항목 번호·이름 |
| `data/iso27001.json` | ISO/IEC 27001:2022 본문 조항(§)과 부속서 A 통제. 한국어 이름은 SecureNomad가 붙인 짧은 이름(표준 원문 아님) |
| `data/mapping.json` | ISMS-P 항목 → ISO 조항·통제 목록, 비고(note), 표시(flag: `kr` 국내 특화, `partial` 부분 대응) |
| `data/guide.json` | ISMS-P 항목마다 요지(`req`)와 흔한 결함(`gap`), 표시용 `tags`(예: `"강화"`를 넣으면 '강화 인증' 표시·걸러 보기가 생김). 직접 쓴 초안 |
| `data/laws.json` | 법령 카드: 묶음(group), 적용 대상, 요약, 최근 변경(recent), 주요 조문(articles: 조문 번호·직접 쓴 제목·`isms`·`iso`), 연관 법령(related). 기준일 `asOf` |

## 규칙
- 매핑을 고칠 때는 `mapping.json`의 `refs`만 바꾼다. 없는 통제를 적으면 빌드가 멈춘다.
- 표준 원문 문장을 옮겨 적지 않는다(ISO 원문은 저작권 대상). 번호와 짧은 이름, 직접 쓴 비고만 둔다.
- 빌드하면 `dist/control-first-mapping.csv`(엑셀용 매핑표)도 함께 만든다.
- 법령 카드의 요약·조문 설명은 직접 쓴다. 조문이 가리키는 ISMS-P 항목·ISO 통제·연관 법령이 없으면 빌드가 멈춘다. 법령이 바뀌면 `recent`와 `asOf`를 함께 고친다.
- 검토가 끝나면 `build.py`의 `DRAFT = False`로 바꾼다. 그 전에는 검색 노출을 막고(`noindex`, `robots.txt`) 초안 띠를 보인다.
