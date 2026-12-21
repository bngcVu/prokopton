# Verifix - mô tả bài toán, cấu trúc và luồng


## Mô tả bài toán

Dự án xây một AI agent tự điều tra mã nguồn để xác minh lỗ hổng theo OWASP Top 10:2025, loại bỏ báo sai và đề xuất cách sửa. Giai đoạn sau sẽ comment trực tiếp lên pull request.

**Trạng thái:** MVP A05 chạy được: `verifix verify` (một finding) và `verifix scan` (cả repo, ra `report.json` và `report.md`), có trace từng bước, ba tool `read_file`, `search_code`, `find_callers`, và bộ eval 29 finding trên Juice Shop. Chưa làm: bước tự kiểm tra (self-reflection), A01, chain lọc `preprocess/`, `storage/`. Kết quả eval và giới hạn ở mục [Kết quả eval](#kết-quả-eval).

*Phiên bản OWASP:* dự án dùng OWASP Top 10:2025, bản mới nhất của danh sách rủi ro ứng dụng web. Bản này được công bố tháng 11/2025 và hoàn thiện tháng 1/2026; năm 2026 không có bản web Top 10 mới.

*Tên dự án:* **Verifix** (verify + fix), AI agent xác minh và đề xuất sửa lỗ hổng bảo mật theo OWASP Top 10:2025. Repo GitHub: `verifix-security-agent`.

**Bối cảnh.** Các công cụ quét tĩnh (SAST) như Semgrep tìm lỗi dựa trên mẫu code. Chúng nhanh nhưng có hai điểm yếu lớn:

- **Báo sai nhiều (false positive):** công cụ không hiểu ngữ cảnh, ví dụ input đã được validate ở hàm khác nhưng vẫn bị báo là SQL injection. Lập trình viên mất thời gian lọc và dần bỏ qua cảnh báo.
- **Bỏ sót lỗi logic (false negative):** những lỗi như thiếu kiểm tra quyền (A01 Broken Access Control) không có mẫu cố định, nên công cụ dựa trên pattern gần như không phát hiện được.

**Giải pháp.** Agent dùng LLM làm “bộ não” (gọi qua API) và một bộ tool để tự đọc file, tìm định nghĩa hàm, truy vết nơi gọi hàm. Với mỗi cảnh báo, agent tự quyết định cần xem thêm gì, thu thập bằng chứng, rồi kết luận đây là lỗi thật hay báo sai, kèm dòng code làm bằng chứng và cách sửa.

**Điểm khác biệt so với một pipeline gọi LLM thông thường:** số bước và tool sử dụng thay đổi theo từng trường hợp, do agent tự quyết định. Kết quả được đo bằng precision/recall trên bộ dữ liệu có đáp án.

## So sánh với sản phẩm có sẵn

Ý tưởng dùng LLM để lọc báo sai và sửa lỗi đã có trong sản phẩm thương mại. Dự án không cạnh tranh với chúng, mà tái hiện ý tưởng đó dưới dạng mở: agent tự điều tra nhiều bước, đo kết quả công khai và tái lập được.

| Sản phẩm | Làm gì | Hạn chế đối với mục tiêu của dự án |
| --- | --- | --- |
| [Semgrep Assistant](https://semgrep.dev/docs/semgrep-assistant/overview) | Dùng LLM đọc ngữ cảnh quanh finding để tự triage báo sai; theo công bố của Semgrep, độ chính xác trên 95% khi phân loại false positive | Nền tảng thương mại, đóng; không xem được agent suy luận ra sao |
| [GitHub Copilot Autofix](https://docs.github.com/en/code-security/concepts/code-scanning/copilot-autofix-for-code-scanning) | Sinh bản sửa cho cảnh báo CodeQL, kiểm tra lại bằng cách chạy lại CodeQL; miễn phí cho repo public | Tập trung vào sửa lỗi, không xác minh cảnh báo đúng hay sai; chỉ dùng với CodeQL |
| [Snyk Code (Agent Fix)](https://snyk.io/blog/ai-code-security-snyk-autofix-deepcode-ai) | SAST riêng của Snyk kèm tối đa 5 gợi ý sửa cho mỗi lỗi | Engine và model độc quyền; tài liệu ghi chưa hỗ trợ sửa lỗi trải qua nhiều file |
| **Dự án này** | Agent tự gọi tool để truy vết code qua nhiều file, kết luận lỗi thật hay báo sai, kèm bằng chứng và cách sửa | Phạm vi nhỏ (A05, rồi A01); chất lượng phụ thuộc model LLM |

**Điểm khác biệt:**

- **Minh bạch:** mỗi bước suy luận và mỗi lần gọi tool đều được ghi lại, xem lại được.
- **Đo được và tái lập được:** eval trên OWASP Juice Shop, ai cũng chạy lại được để kiểm chứng con số.
- **Không khóa vào nhà cung cấp:** đổi model Claude và endpoint qua cấu hình; model chạy local bằng Ollama là hướng mở rộng, chưa làm.
- **Hướng tới lỗi logic:** A01 Broken Access Control là chỗ công cụ dựa trên pattern yếu nhất, và là bước mở rộng sau MVP.

## Mục tiêu và phạm vi MVP

MVP trong 2 tuần tập trung vào A05 (Injection), chạy bằng CLI, có số liệu eval trên OWASP Juice Shop. A01 là mục tiêu mở rộng nếu còn thời gian.

| Hạng mục | Trong MVP | Để sau |
| --- | --- | --- |
| Hạng mục OWASP | A05 Injection (SQL injection, XSS, command injection) | A01 Broken Access Control, A03 Supply Chain, A10 Exceptional Conditions |
| Số agent | 1 agent với vòng lặp ReAct | Orchestrator, agent chuyên trách, reviewer agent |
| Đầu vào | Kết quả Semgrep trên một repo local | Webhook từ pull request |
| Đầu ra | Báo cáo JSON và Markdown | Comment lên PR, SARIF lên GitHub Security, dashboard |
| Lưu trữ | File JSON | PostgreSQL |
| Hạ tầng | CLI, GitHub Actions cho CI của dự án | FastAPI, Redis queue, worker |
| Ngôn ngữ code được phân tích | JavaScript/TypeScript (Juice Shop) | Python và ngôn ngữ khác |

**Tiêu chí hoàn thành MVP:**

1. Chạy `verifix scan <repo>` cho ra báo cáo các finding A05 đã được agent xác minh.
2. Mỗi kết luận có verdict, độ tin cậy, dòng code làm bằng chứng và cách sửa; mỗi bước điều tra được ghi vào file trace.
3. Bộ eval khoảng 20–30 finding có đáp án, báo cáo precision/recall của 3 cấu hình: Semgrep thuần, LLM gọi một lần không có tool, và agent có tool.
4. Code qua `ruff`, `mypy` và `pytest` trong CI.

## Cách chạy

Cần Python 3.10 trở lên và [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
```

Tạo file `.env` ở thư mục gốc (git đã bỏ qua file này, **không commit key**). Chọn một trong hai cách.

Dùng API của Anthropic:

```text
ANTHROPIC_API_KEY=<key>
VERIFIX_MODEL=claude-sonnet-5-5
```

Dùng gói OpenCode Go (cấu hình đang dùng khi phát triển):

```text
ANTHROPIC_AUTH_TOKEN=<key OpenCode>
ANTHROPIC_BASE_URL=https://opencode.ai/inference/go/anthropic
ANTHROPIC_CUSTOM_HEADERS="x-opencode-session: verifix-local"
VERIFIX_MODEL=claude-haiku-5-5
```

Chạy trên finding mẫu:

```powershell
uv run --env-file .env verifix verify tests/fixtures/sqli.json --repo tests/fixtures/sample_app
uv run --env-file .env verifix verify tests/fixtures/validated.json --repo tests/fixtures/sample_app
```

Kết quả mong đợi lần lượt là `true_positive` và `false_positive`. Kết quả in ra màn hình và ghi vào `verifix-out/verdict.json`. Với finding khác, đưa vào output của `semgrep --json` và chọn bằng `--index`.

Quét cả repo (cần cài `semgrep`, hoặc truyền output có sẵn bằng `--findings`):

```powershell
uv run --env-file .env verifix scan <repo> --out verifix-out
uv run --env-file .env verifix scan <repo> --findings semgrep.json --out verifix-out
```

Kết quả: `report.json`, `report.md` và một file trace cho mỗi finding trong `verifix-out/traces/`. Semgrep bỏ qua thư mục tên `tests/` theo mặc định, nên đừng quét thử trên fixture trong `tests/`.

| Biến môi trường | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `VERIFIX_MODEL` | `claude-opus-5-5` | Model dùng để điều tra |
| `VERIFIX_MAX_STEPS` | 8 (tối đa 8) | Số lượt gọi model tối đa |
| `VERIFIX_TOKEN_BUDGET` | 60000 | Ngân sách token mỗi finding |
| `VERIFIX_MIN_CONFIDENCE` | 0.6 | Thấp hơn thì ghi `uncertain` |

Kiểm tra code (không cần key):

```powershell
uv run ruff check .
uv run mypy src eval
uv run pytest
```

## Kiến trúc tổng thể

Hệ thống có ba tầng: lấy và lọc finding, agent điều tra, rồi xuất báo cáo và đo kết quả.

```mermaid
flowchart TB
    repo["Repo cần quét<br/>Juice Shop (TS/JS)"] --> semgrep["Semgrep<br/>p/owasp-top-ten"]
    semgrep --> adapter["SemgrepAdapter<br/>JSON thành Finding"]
    adapter --> chain["Chain lọc<br/>Dedupe, test, secret"]
    subgraph core["Agent core"]
        tools["ToolRegistry<br/>read_file, search_code, find_callers"]
        runner["AgentRunner<br/>Vòng lặp ReAct, tối đa 8 bước<br/>Trả về Verdict (Pydantic)"]
        llm["LLMProvider<br/>Claude (Ollama: dự kiến)<br/>Decorator: cache, retry, đếm token"]
        trace["Trace<br/>Log từng bước ra JSON"]
        tools <--> runner
        runner <--> llm
        runner --> trace
    end
    chain --> runner
    runner --> report["ReportBuilder<br/>Báo cáo JSON, Markdown"]
    report --> repository["FindingRepository<br/>Lịch sử, file JSON"]
    report --> evalh["Eval harness<br/>Precision, recall, F1"]
```

Finding đi từ Semgrep qua `SemgrepAdapter` và chain lọc vào `AgentRunner`. Agent gọi tool và LLM qua lại cho đến khi có kết luận, rồi `ReportBuilder` lưu kết quả và đưa sang eval để chấm điểm.

## Cấu trúc thư mục

Code chia theo trách nhiệm: mỗi thư mục trong `src/verifix/` là một module độc lập, giao tiếp với nhau qua interface trong file `base.py`.

```text
verifix-security-agent/
├── pyproject.toml            # dependencies, cấu hình ruff, mypy, pytest
├── README.md
├── .github/workflows/ci.yml  # lint + type check + test mỗi lần push
├── docs/
│   ├── mindmap.xmind         # phân rã top-down
│   ├── design-patterns.md    # vì sao dùng từng pattern
│   └── adr/                  # Architecture Decision Records
├── src/verifix/
│   ├── cli.py                # lệnh: verifix verify, verifix scan
│   ├── config.py             # đọc config, API key từ biến môi trường
│   ├── domain/
│   │   └── models.py         # Finding, Evidence, Verdict (Pydantic)
│   ├── sources/              # lấy finding từ công cụ quét
│   │   ├── base.py           # interface FindingSource
│   │   ├── semgrep.py        # SemgrepAdapter
│   │   ├── semgrep_runner.py # chạy semgrep CLI
│   │   └── factory.py        # chọn source theo config
│   ├── preprocess/           # lọc và làm sạch finding
│   │   ├── chain.py          # Handler cơ sở
│   │   ├── dedupe.py
│   │   ├── skip_tests.py
│   │   └── mask_secrets.py
│   ├── llm/
│   │   ├── base.py           # interface LLMProvider
│   │   ├── anthropic.py
│   │   ├── ollama.py
│   │   └── decorators.py     # cache, retry, đếm token
│   ├── tools/                # tool agent được phép gọi
│   │   ├── base.py           # interface Tool
│   │   ├── registry.py
│   │   ├── read_file.py
│   │   ├── search_code.py
│   │   └── find_callers.py
│   ├── agent/
│   │   ├── runner.py         # agent loop (ReAct)
│   │   ├── state.py          # trạng thái một cuộc điều tra
│   │   ├── reflect.py        # bước tự kiểm tra kết luận
│   │   ├── trace.py          # ghi log từng bước ra JSON
│   │   └── prompts/a05_injection.md
│   ├── report/
│   │   ├── builder.py        # ReportBuilder
│   │   └── renderers.py      # JSON, Markdown
│   └── storage/
│       └── repository.py     # FindingRepository (file JSON)
├── eval/
│   ├── labels/juice_shop.json  # đáp án do mình gán
│   ├── labels/verification.md  # kiểm chứng bằng cách khai thác thật trên Juice Shop
│   ├── strip_repo.py         # tạo bản Juice Shop đã xóa comment gợi ý đáp án
│   ├── run_eval.py
│   ├── metrics.py            # precision, recall, F1
│   └── results/              # kết quả các lần chạy
└── tests/
    ├── fixtures/             # output Semgrep mẫu, file code mẫu
    └── unit/
```

Quy ước: logic nghiệp vụ chỉ phụ thuộc vào interface trong `base.py`, không import trực tiếp `semgrep.py` hay `anthropic.py`. Nhờ đó có thể mock trong test và thêm công cụ mới mà không sửa code cũ.

## Thành phần chính và design patterns

Mỗi module gắn với một pattern giải quyết đúng một vấn đề cụ thể, không thêm pattern chỉ để cho đủ số.

| Module | Trách nhiệm | Pattern | Vấn đề pattern giải quyết |
| --- | --- | --- | --- |
| `sources/` | Đọc output của Semgrep, đổi về `Finding` | Adapter, Factory Method | Thêm CodeQL hay Bandit mà không sửa agent |
| `preprocess/` | Bỏ trùng, bỏ file test, che secret | Chain of Responsibility | Thêm hoặc đổi thứ tự bước lọc mà không sửa bước khác |
| `llm/` | Gọi LLM, trả về tool call hoặc câu trả lời | Strategy | Thêm provider khác (ví dụ Ollama, dự kiến) mà không sửa agent |
| `llm/decorators.py` | Cache, retry, đếm token và chi phí | Decorator | Thêm tính năng phụ mà không sửa provider |
| `tools/` | Đọc file, tìm code, tìm nơi gọi hàm | Command, Registry | Mỗi tool là một đối tượng có schema, dễ thêm và dễ test |
| `agent/runner.py` | Vòng lặp điều tra một finding | Template Method | Khung chung, mỗi hạng mục OWASP chỉ đổi prompt và tool |
| `agent/state.py` | Theo dõi bước, giới hạn, kết luận | State | Rõ ràng khi nào agent tiếp tục, dừng hay hết ngân sách |
| `report/` | Dựng báo cáo JSON, Markdown | Builder | Dựng báo cáo từng phần, nhiều định dạng |
| `storage/` | Lưu và đọc lịch sử finding | Repository | Đổi file JSON sang PostgreSQL mà không sửa logic |

**SOLID thể hiện ở đâu:**

- **Single Responsibility:** mỗi tool, mỗi handler trong chain chỉ làm một việc.
- **Open/Closed:** thêm nguồn quét, LLM provider hay tool mới bằng cách thêm class, không sửa class cũ.
- **Liskov Substitution:** mọi `LLMProvider` thay thế được cho nhau, kể cả `FakeLLMProvider` dùng trong test.
- **Interface Segregation:** `Tool` chỉ có `name`, `schema` và `run()`; agent không cần biết gì thêm.
- **Dependency Inversion:** `AgentRunner` nhận `LLMProvider` và `ToolRegistry` qua constructor, không tự khởi tạo.

**Guardrails của agent:** tool chỉ được đọc, không ghi hay chạy code; chỉ đọc file bên trong repo đang quét; secret được che trước khi gửi cho LLM; tối đa 8 bước và có ngân sách token cho mỗi finding.

**Trace (monitoring agent):** mỗi lần điều tra một finding được ghi ra một file JSON gồm từng bước suy luận, tool đã gọi, kết quả tool, số token và thời gian. Trace dùng để debug khi agent kết luận sai, lấy số liệu chi phí cho eval và trình bày trong demo.

**Tự kiểm tra (self-reflection):** trước khi trả `Verdict`, agent chạy thêm một bước tự phản biện: bằng chứng có đúng không, có đường đi nào của dữ liệu bị bỏ sót không. Song song, code kiểm tra các dòng được trích dẫn có thật sự tồn tại trong file. Bước này bật tắt được bằng cấu hình để đo hiệu quả trong eval.

## Luồng xử lý

Mỗi finding được điều tra riêng trong một vòng lặp ReAct: LLM suy luận, gọi tool để lấy thêm bằng chứng, lặp lại đến khi đủ bằng chứng hoặc chạm giới hạn 8 bước.

```mermaid
flowchart TB
    cli["Chạy verifix scan"] --> scan["Semgrep, chain lọc"]
    scan --> next["Lấy finding kế tiếp"]
    next -- "hết finding" --> out["Báo cáo, eval"]
    subgraph loop["Agent loop cho một finding (tối đa 8 bước)"]
        llm["LLM suy luận"] --> decide{"Đủ bằng chứng?"}
        decide -- "chưa" --> tool["Gọi tool (chỉ đọc)"]
        tool --> observe["Nạp kết quả tool"]
        observe --> llm
        decide -- "đủ, hoặc hết 8 bước" --> reflect["Tự kiểm tra<br/>trích dẫn, đường đi dữ liệu"]
        reflect -- "phát hiện thiếu sót" --> llm
        reflect -- "ổn" --> verdict["Ghi Verdict + trace"]
    end
    next --> llm
    verdict -- "finding tiếp theo" --> next
```

1. Người dùng chạy `verifix scan <repo>`.
2. Semgrep quét repo; `SemgrepAdapter` đổi kết quả thành danh sách `Finding`; chain lọc bỏ trùng, bỏ file test và che secret.
3. Với mỗi finding, `AgentRunner` gửi cho LLM: mô tả finding, đoạn code quanh dòng bị báo, checklist A05 và danh sách tool.
4. LLM chọn một trong hai: gọi tool (ví dụ `find_callers` để xem input đến từ đâu, có được validate không), hoặc trả về kết luận.
5. Kết quả tool được nạp lại vào ngữ cảnh và vòng lặp tiếp tục.
6. Khi đủ bằng chứng, agent chạy bước tự kiểm tra (trích dẫn có thật không, có đường đi dữ liệu nào bị bỏ sót không), rồi trả về `Verdict`: `true_positive` hoặc `false_positive`, độ tin cậy, dòng code làm bằng chứng và cách sửa. Hết 8 bước mà chưa kết luận thì ghi `uncertain` để người xem lại.
7. Hết finding, `ReportBuilder` xuất báo cáo JSON và Markdown; `run_eval.py` so kết quả với nhãn để tính precision và recall.

## Đánh giá (eval)

Agent được chấm bằng bộ 20–30 finding A05 trên OWASP Juice Shop, mỗi finding có đáp án do mình tự gán sau khi đọc code.

**Cách làm:**

1. Chạy Semgrep với bộ rule `p/owasp-top-ten` trên source của Juice Shop.
2. Với mỗi finding A05, đọc code và gán nhãn `true_positive` hoặc `false_positive`, ghi lý do ngắn vào `eval/labels/juice_shop.json`.
3. `run_eval.py` chạy agent trên từng finding rồi so với nhãn.
4. So sánh các cấu hình: (A) Semgrep thuần, coi mọi finding là lỗi thật; (B) LLM gọi một lần với finding và đoạn code, không có tool; (C) agent có tool; (D) agent có tool và bước tự kiểm tra, nếu kịp làm. So sánh B với C chứng minh phần agent thật sự có giá trị.

| Chỉ số | Ý nghĩa |
| --- | --- |
| Precision | Trong số finding agent giữ lại là lỗi thật, bao nhiêu % đúng là lỗi thật |
| Recall | Trong số lỗi thật, agent giữ lại được bao nhiêu % (không loại nhầm) |
| F1 | Trung bình điều hòa của precision và recall |
| Tỉ lệ báo sai loại được | Số false positive agent loại đúng chia cho tổng false positive |
| Chi phí và thời gian | Số token, số bước và giây trung bình cho mỗi finding |

**Mục tiêu:** agent (C) có precision cao hơn cả Semgrep thuần (A) và LLM gọi một lần (B), trong khi recall không giảm quá 10% so với A. Bảng kết quả cuối cùng đưa vào README.

*Số liệu gộp:* A05 trong MVP gồm SQL injection, XSS và command injection. Với 20–30 finding, mỗi loại chỉ có vài mẫu nên số liệu tách theo loại sẽ nhiễu; dự án báo cáo số liệu gộp cho cả A05.

Test đơn vị không gọi LLM thật: dùng `FakeLLMProvider` trả về câu trả lời cố định để test agent loop, tool và chain lọc.

## Kết quả eval

Bộ nhãn gồm 29 finding injection trên OWASP Juice Shop (commit `2ce4a9b3f`): 9 lỗi thật, 20 báo sai. Nhãn do mình gán sau khi đọc code và được commit trước khi chạy agent (xem lịch sử git). Model: `claude-haiku-5-5`. Agent chạy trên bản đã xóa comment gợi ý đáp án bằng `eval/strip_repo.py`.

| Cấu hình | Precision | Recall | F1 | Báo sai loại được | `uncertain` | Kết luận dứt khoát đúng | Token TB | Giây TB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A: Semgrep thuần | 31% | 100% | 47% | 0% | 0 | 9/29 | 0 | 0 |
| B: LLM một lần, không tool | 100% | 100% | 100% | 100% | 2 | 27/29 | 3.8k | 8,5 |
| C: agent có tool | 100% | 89% | 94% | 100% | 0 | 28/29 | 11,6k | 18,5 |

`uncertain` được tính là giữ lại finding (đúng nguyên tắc "không chắc thì giữ"). Vì vậy B có thể được điểm cao khi `uncertain` của nó rơi đúng vào lỗi thật, nên cột "Kết luận dứt khoát đúng" (verdict khớp nhãn, không tính `uncertain`) phản ánh sát hơn. Kết quả đầy đủ ở `eval/results/claude-haiku-5-5-v2.json`.

**Nhận xét trung thực:**

- Cả B và C đều loại sạch 20 báo sai của Semgrep (precision từ 31% lên 100%). Phần lớn finding sai là Sequelize tham số hóa mà Semgrep nhầm là NoSQL; một lần đọc code quanh dòng đã đủ để model nhận ra.
- Agent (C) **không vượt rõ rệt** LLM một lần (B) trên bộ này: C đúng dứt khoát 28/29 so với 27/29, nhưng tốn gấp 3 token và 2 lần thời gian, và recall thấp hơn (89%, bỏ sót #78). Mục tiêu "C hơn B" của README chưa được chứng minh bằng 29 mẫu.
- Lần chạy đầu (`claude-haiku-5-5.json`) cho C precision 80%, F1 84% do lỗi trong code kiểm bằng chứng: model chép thiếu dấu `,` hoặc `;` cuối dòng nên bị hạ thành `uncertain` oan. Đã sửa (`agent/evidence.py`, có test) và chạy lại ra `claude-haiku-5-5-v2.json`; file cũ được giữ để đối chiếu.
- **Finding #78 (XSS ở phụ đề video):** agent kết luận báo sai, nhưng nhãn là lỗi thật. Đã kiểm chứng bằng cách chạy Juice Shop trong Docker và khai thác: lỗi zip-slip ở `routes/fileUpload.ts` ghi đè file phụ đề, nội dung này được chèn không escape vào thẻ `<script>`. Agent chỉ đọc quanh dòng bị báo nên không thấy bước ghi đè. Chi tiết ở `eval/labels/verification.md`.

**Giới hạn của bộ eval:**

- 29 mẫu là nhỏ; lệch về một họ mẫu (khoảng 17 finding là route Sequelize tương tự nhau). Chênh lệch 1 finding giữa B và C nằm trong nhiễu.
- Juice Shop nổi tiếng, model có thể đã biết các lỗi này. `strip_repo.py` chỉ giảm bớt (xóa comment `vuln-code-snippet`, file lời giải); tên biến như `challengeUtils.solveIf(challenges.xChallenge, ...)` vẫn lộ ý đồ. Số liệu có thể cao hơn thực tế trên code lạ.
- Nhãn gán bằng đọc code. Chỉ 7/29 finding được kiểm chứng trực tiếp bằng khai thác thật (#51, #57, #58, #60, #69, #78, #93; #51 là đại diện cho nhóm route Sequelize, thử trên 1 route chứ không phải từng route); phần còn lại chỉ dựa trên đọc code, trong đó #70–#73 (phụ thuộc challenge) chưa thử cả hai nhánh bật/tắt.
- Chỉ chạy một lần, một model, nên chưa đo được độ biến thiên giữa các lần chạy.
- A01 chưa làm; bước tự kiểm tra và cấu hình D chưa làm.

## Rủi ro và cách xử lý

Rủi ro lớn nhất là agent kết luận sai một cách tự tin; mọi biện pháp dưới đây nhằm buộc agent đưa bằng chứng kiểm tra được.

| Rủi ro | Hậu quả | Cách xử lý |
| --- | --- | --- |
| LLM kết luận sai hoặc bịa bằng chứng | Loại nhầm lỗi thật, báo cáo không đáng tin | Bắt trích số dòng code thật; code kiểm tra lại các dòng đó có tồn tại không; độ tin cậy thấp thì ghi `uncertain` |
| Agent loại nhầm lỗi thật (giảm recall) | Bỏ sót lỗ hổng, nguy hiểm hơn báo sai | Theo dõi recall riêng trong eval; khi không chắc thì giữ finding lại thay vì loại |
| Nhãn eval do chính mình gán, có thể thiên lệch | Con số eval đẹp nhưng không thật | Ghi lý do cho từng nhãn; đối chiếu với các lỗi đã biết của Juice Shop; gán nhãn trước khi chạy agent |
| Code bị quét chứa prompt injection (ví dụ comment ra lệnh cho agent) | Agent bị dắt tới kết luận sai | Đặt code trong khối dữ liệu rõ ràng của prompt, dặn model coi đó là dữ liệu; tool chỉ đọc, không chạy code |
| Lộ secret khi gửi code cho LLM | Rò rỉ khóa, mật khẩu | Chain lọc che secret trước khi gửi; chỉ quét repo của mình hoặc repo mẫu |
| Chi phí API vượt dự kiến | Tốn tiền, không chạy hết eval | Ngân sách token cho mỗi finding; cache prompt; dùng Claude Haiku 5.5 khi phát triển |
| Không kịp 2 tuần | Thiếu eval hoặc demo | Giữ MVP ở A05 và CLI; nếu trễ, cắt theo thứ tự: cấu hình D, rồi tool find\_callers; A01, PR comment là mục mở rộng |

## Kế hoạch 2 tuần và hướng mở rộng

Dự án chạy trong 2 cuối tuần: cuối tuần đầu học nền tảng và có agent chạy được, cuối tuần sau đo kết quả, hoàn thiện và demo.

**Cuối tuần 1 (19–20/12): nền tảng và agent đầu tiên**

- [ ] Đọc OWASP Top 10:2025, nắm kỹ A05 và đọc qua A01
- [ ] Chạy Juice Shop bằng Docker, thử 2–3 thử thách và đọc code chỗ lỗi
- [ ] Chạy Semgrep trên Juice Shop, gán nhãn khoảng 10 finding đầu tiên
- [ ] Viết script tool calling với tool `read_file`
- [ ] Viết agent loop tối thiểu, trả về `Verdict` theo schema Pydantic
- [ ] Dựng repo với `ruff`, `pytest`, interface `FindingSource` và `LLMProvider`

**Cuối tuần 2 (26–27/12): eval, hoàn thiện, demo**

- [x] Thêm tool `search_code` và `find_callers`
- [x] Gán nhãn đủ 20–30 finding, chạy `run_eval.py`, so sánh 3 cấu hình A, B, C, ghi bảng kết quả
- [ ] Refactor theo các pattern trong bảng thành phần, viết `design-patterns.md` và 2–3 ADR
- [x] CI chạy `ruff`, `mypy`, `pytest`
- [x] Viết README: bài toán, kiến trúc, cách chạy, kết quả eval
- [ ] Quay video demo 3–5 phút
- [x] Ghi trace từng bước ra file JSON
- [ ] Nếu còn thời gian: bước tự kiểm tra và cấu hình D trong eval

**Hướng mở rộng sau MVP:**

1. Agent A01 tự điều tra route thiếu kiểm tra quyền và lỗi IDOR.
2. A03 quét dependency bằng OSV-Scanner, A10 tìm lỗi xử lý ngoại lệ và logic fail-open.
3. Chạy tự động khi có pull request, comment kết quả và upload SARIF lên GitHub Security.
4. Multi-agent gồm orchestrator, agent chuyên trách từng hạng mục và reviewer agent.
5. FastAPI, Redis queue, PostgreSQL, Langfuse để trace và dashboard.