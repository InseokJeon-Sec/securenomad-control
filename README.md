# Control First

control.securenomad.kr — ISMS-P 인증기준 101개 항목과 ISO/IEC 27001:2022(본문 4~10장, 부속서 A 93개 통제)를 서로 연결해 찾아보는 표. SecureNomad의 관리적 보안 축.

```
python3 -m unittest    # 매핑 검사
python3 build.py       # docs/ 생성 (표준 라이브러리만 사용)
```

배포: GitHub Pages "Deploy from a branch" → `main` / `docs`. 데이터를 고치면 위 두 명령을 돌리고 `docs/`까지 함께 커밋한다.
(`.github/workflows/deploy.yml`로 Actions 배포도 가능하지만, 원격 도구로는 그 위치에 파일을 둘 수 없어 지금은 쓰지 않는다.)

## 데이터
| 파일 | 내용 |
|---|---|
| `data/isms-p.json` | ISMS-P 인증기준 (2023.10.31 개정 기준) 분류·항목 번호·이름 |
| `data/iso27001.json` | ISO/IEC 27001:2022 본문 조항(§)과 부속서 A 통제. 한국어 이름은 SecureNomad가 붙인 짧은 이름(표준 원문 아님) |
| `data/mapping.json` | ISMS-P 항목 → ISO 조항·통제 목록, 비고(note), 표시(flag: `kr` 국내 특화, `partial` 부분 대응) |

## 규칙
- 매핑을 고칠 때는 `mapping.json`의 `refs`만 바꾼다. 없는 통제를 적으면 빌드가 멈춘다.
- 표준 원문 문장을 옮겨 적지 않는다(ISO 원문은 저작권 대상). 번호와 짧은 이름, 직접 쓴 비고만 둔다.
- 검토가 끝나면 `build.py`의 `DRAFT = False`로 바꾼다. 그 전에는 검색 노출을 막고(`noindex`, `robots.txt`) 초안 띠를 보인다.
