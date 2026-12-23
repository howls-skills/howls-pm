# Changelog

Format theo [Keep a Changelog](https://keepachangelog.com), version theo [Semantic Versioning](https://semver.org).

## [Unreleased]

## [11.1.0] - 2026-12-23

### Added

- `pm-evolve`: lệnh `probe <tên>` chạy thử một skill dự án trên task cũ trước khi bạn quyết định cài. Skill lấy tối đa 2 bài học có run cũ còn commit gốc và cắt mỗi task thành một lát nhỏ. Hai worker làm cùng một brief trên hai bản sao của commit đó: một bên được đọc skill, một bên không. Worker thứ ba viết một phép kiểm từ bài học rồi chạy trên cả hai bản mà không biết bên nào có skill.
- `probe` in bảng so sánh và một dòng kết luận `helps`, `no difference` hoặc `worse`. Với `no difference` và `worse`, skill đề nghị chọn `[N]o`. Lệnh không cài gì, không sửa bài học và không để lại gì trong repo.
- Ở bước duyệt `[Y/E/N]`, `pm-evolve` in thêm một dòng nhắc khi skill có bài học chạy thử lại được.

## [11.0.0] - 2026-12-17

### Added

- `pm-init`: xem trước rồi hỏi bạn có muốn cài hook `pre-commit` hay không. Hook chạy `wiki.mjs check --staged` của `howls-lib` và chặn commit khi code đổi mà changelog hoặc tài liệu chưa cập nhật.
- `pm-init`: khối `howl:context` trong `AGENTS.md` có thêm mục "Documentation and changelog": mọi thay đổi phải cập nhật trang wiki liên quan và ghi changelog, phát hành chỉ qua `devops-release`.

### Changed

- **BREAKING:** `pm-orchestrate` chuyển bước tài liệu từ sau nghiệm thu lên **trước Gate 2**, áp dụng cho mọi cỡ việc. Dev chạy `dev-docs sync` một lần trên nhánh tích hợp; `wiki.mjs check --base` phải đạt thì run mới tới Gate 2.
- **BREAKING:** dòng `changelog:` của ledger ghi kèm kết quả kiểm tra (`<n bullets> · check ok` hoặc `no wiki`), không còn giá trị `none`. `resume_check.sh` coi dòng này là dấu hiệu đã xong bước tài liệu (bước 5), trước đây là bước 6.
- Câu hỏi Gate 2, báo cáo run và khối `### Done` nêu kết quả kiểm tra tài liệu; dự án chưa có wiki thì khối `### Done` gợi ý `dev-docs wiki init`.

## [10.0.1] - 2026-12-16

### Changed

- README bỏ địa chỉ máy chủ git dự phòng cá nhân; remote dự phòng giờ khai báo trong file cấu hình riêng của `install.sh` (marketplace).

## [10.0.0] - 2026-12-15

### Added

- `pm-orchestrate` ghi báo cáo run dạng HTML `.howl/pm/reports/<slug>.html` từ `templates/report.template.html` (tạo bằng `html-doc.mjs new` của `howls-lib`). Trước Gate 1, PM viết mục tiêu và phạm vi bằng lời dễ hiểu, sơ đồ thứ tự task, bảng task, liên kết tới SRS/design và các rủi ro còn mở. Ở Gate 2, PM bổ sung kết luận nghiệm thu của tester kèm liên kết báo cáo test, tóm tắt review và ảnh chụp tính năng đã chạy trong `.howl/pm/reports/<slug>.assets/` (bỏ qua khi không có giao diện). Khối Gate 1, câu hỏi Gate 2 và khối `### Done` chỉ nêu đường dẫn file. Khi lưu trữ run, báo cáo vẫn giữ nguyên chỗ cũ.

### Changed

- Đường dẫn SRS và design mà PM đọc, ghi vào plan, ledger và brief đổi sang `.howl/ba/srs/<slug>.html` và `.howl/ba/design/<slug>.html`; file `.md` của run cũ vẫn được đọc như trước. Plan, ledger và các file máy đọc khác vẫn là Markdown.
- `set_status.sh` đổi trạng thái của tài liệu `.html` qua `<meta name="howl:status">` bằng `html-doc.mjs meta` của `howls-lib` (vẫn giữ `.bak`); file `.md` cũ vẫn đổi dòng `status:` của front matter như trước.
- `run_scan.sh` tìm bản nháp trong cả `srs/*.html`, `design/*.html` lẫn `.md` cũ; `resume_check.sh` nhận SRS/design `.html` và báo cáo tester `Report_*.html` khi đối chiếu artifact. Khi gặp tài liệu `.html` mà không tìm thấy `howls-lib` (`HOWLS_LIB` hoặc cài cạnh các skill), hai script `set_status.sh` và `run_scan.sh` báo rõ và thoát mã 2.

## [9.1.0] - 2026-12-14

### Added

- `pm-init` (`scripts/init_context.py --plan|--apply`): script dựng khung `.howl/`, block `howl:context` của `AGENTS.md` (giữ `## Known pitfalls`, bỏ qua dòng provenance khi so), block import `CLAUDE.md`, wrapper Playwright và mục `mcpServers.playwright` của `.mcp.json`; `--plan` chỉ in diff + trạng thái, `--apply` mới ghi; thay thế/di chuyển chỉ khi có cờ `--replace-wrapper`, `--replace-mcp`, `--move-legacy` sau khi bạn đồng ý.
- `pm-case-study` (`scripts/study.py recall|search|lint|promote`): `recall` khớp tag/Trigger, xếp hạng, tối đa 5 (không lấy ca chỉ trùng `area`); `search` tối đa 10; lệnh mới `lint` kiểm frontmatter, thân case, cổng chất lượng, secret/hostname và khớp `index.md`; `promote` in diff rồi ghi bằng `--apply`.
- `pm-evolve` (`scripts/doctor.py`, `scripts/install_skill.sh`): `doctor` in bảng phán quyết chỉ đọc (orphan, conflict, duplicate, stale citation, malformed, layout, missing hint) kèm bằng chứng version; `install_skill.sh` cài bản nháp đã duyệt + symlink và chuyển case thành viên sang `evolved`.
- `pm-orchestrate` thêm `scripts/` cho các bước tất định, mỗi script có `--self-check`, mã thoát 0 / 1 / 2 và dòng tóm tắt cuối: `run_scan.sh` (bước 0.2: ledger đang mở, file phụ, bản nháp chưa có ledger, phần hoãn còn `todo`), `resume_check.sh <slug>` (bước 1–3 của nghi thức resume, đối chiếu artifact và in dòng `resume: ledger corrected from … to …`), `set_status.sh <file> approved|done` (chỉ đổi dòng `status:` của front matter, giữ `.bak`), `check_batch.py bug-NN [fix-NN]` (kiểm cơ học của PM trước khi chuyển batch), `archive_run.sh <slug> [--apply]` (ba bước lưu trữ ledger; mặc định chỉ in thay đổi).
- `pm-bug-sync`: `export_bugs.py --jira-plan <issue-states.json>` tính trạng thái, transition, comment và tính lũy đẳng cho từng key rồi in khối `### Jira plan`; `--sync-log <results.json>` ghi nối nhật ký `jira-sync-<ngày>.md` (giữ `.bak`).

### Changed

- `pm-init`, `pm-case-study promote`, `pm-evolve doctor` nay phụ thuộc skill thư viện `howls-lib` (`splice-marker.mjs`, `find-skill.sh`); thiếu thư viện thì script báo rõ và thoát mã 2. SKILL.md chỉ còn phần phán đoán và xác nhận, bước tất định chuyển vào script.
- `pm-bug-sync/scripts/export_bugs.py` dùng `parse_table` / `collect` từ `howls-lib` (`batch_table.py`); script `check_batch.py` cũng vậy. Hai script này nay cần cài `howls-lib` (hoặc đặt `HOWLS_LIB`).
- `pm-orchestrate` (`SKILL.md`, `references/flow.md`, `references/run-state.md`, `references/handoff.md`) và `pm-bug-sync` (`references/jira.md`): thay quy tắc tất định bằng lệnh gọi script và cách đọc kết quả; phần phán đoán giữ nguyên.
- Ledger định dạng cũ (front matter có `slug:`, tiêu đề `# Run …` / `# Ledger …`) được `run_scan.sh` và `archive_run.sh` nhận là ledger, không còn bị coi là file phụ.

## [9.0.0] - 2026-12-11

### Changed

- **BREAKING:** `pm-orchestrate` (`references/flow.md`, `references/run-state.md`): chuyển ghi chú khám phá của subagent từ `.howl/pm/runs/<slug>-context.md` vào `.howl/pm/runs/<slug>/context.md`; thư mục `.howl/pm/runs/` chỉ chứa file ledger `.md` (cùng `done/`), mọi file phụ của run nằm trong `.howl/pm/runs/<slug>/` và được dời cùng ledger khi lưu trữ.
- `pm-orchestrate` (`SKILL.md`, `references/flow.md` bước 5, `templates/run-ledger.template.md`): **Gate 2** kèm thêm toàn bộ quyết định ngoài yêu cầu (`unasked decisions`) ghi nhận từ worker trong `## Rulings` của ledger để bạn duyệt trước khi nghiệm thu.
- `pm-orchestrate` (`SKILL.md`, `references/flow.md` bước 6.4, `references/run-state.md`): bắt buộc in khối `### Done — <slug>` ở cuối mọi run (mọi cỡ, sau khi lưu trữ ledger); bước lưu trữ thực hiện trọn 3 bước cùng lúc và chèn 1 dòng vào **đầu** `.howl/pm/runs/done/INDEX.md`.
- `pm-orchestrate` (`SKILL.md` mục `## Repo constraints`): bổ sung quy tắc không ghi ngược secret, token hoặc mật khẩu do người dùng dán vào file hay brief mà chỉ trỏ tới file env hoặc tên biến.
- `pm-orchestrate` (`SKILL.md`, `references/flow.md`, `references/delegation.md`): thay thuật ngữ `merger` bằng `verify & merge (step 3.3)`; dưới executor `pm-orca`, giới hạn tổng worker hoạt động (pane và subagent) theo `MAX_PARALLEL` của `pm-orca` và chỉ giữ mục `## Panes` trong `board.md`.

### Fixed

- `pm-orchestrate` (`SKILL.md` Rule 2, `references/flow.md` bước 1 và 6.4): chép file plan ngoài repo do Plan mode tạo vào `.howl/pm/plans/<slug>.md` sau khi duyệt Gate 1 (trường `plan:` trong ledger luôn trỏ trong repo), và cho phép PM sửa riêng dòng `status:` ở frontmatter của SRS, design, plan sang `approved` / `done` mà không viết lại toàn bộ file.
- `pm-orchestrate` (`references/flow.md` bước 0.2 và 0.7): loại trừ `done/` và thư mục con của từng run khi quét ledger mở `.howl/pm/runs/*.md`, đồng thời kiểm tra `cwd` phải nằm trong repo git khi xét điều kiện sẵn sàng của `pm-orca`.
- `pm-orchestrate` (`references/flow.md` bước 0.2): các file `.md` trong `.howl/pm/runs/` không có tiêu đề `# Run:` được xem là file phụ cũ (không coi là ledger) và dời vào `.howl/pm/runs/<slug>/` (hoặc hỏi người dùng nếu không khớp slug nào).

## [8.0.2] - 2026-12-09

### Changed

- `pm-orchestrate` (`references/flow.md` bước 3, `references/delegation.md`, README): với executor `pm-orca`, bước kiểm + merge do `scripts/merge.sh` của howls-orca 4.0.0 làm (cùng các phép kiểm, thêm kết quả `BLOCKED` khi `<ROOT>` chưa nhận được merge); executor `subagents` vẫn dùng subagent `merger` (`sonnet`).

## [8.0.1] - 2026-12-05

### Fixed

- `pm-orchestrate` (`references/flow.md` bước 1): nhấn mạnh bắt buộc nạp `pm-orca`, chạy `init.sh --slug` và chờ pane `ba` (`agy` `auto-neon`) viết xong bản nháp `.howl/ba/*` **trước** khi vào `EnterPlanMode` (Gate 1), tránh tình huống vào Gate 1 trước rồi mới mở pane BA.

## [8.0.0] - 2026-12-04

Tối ưu mạnh token và tốc độ theo hướng Matt Pocock, đồng thời trả vai BA về pane `ba` riêng trên `agy` (model `auto-neon`) dưới `pm-orca`.

### Added

- Ghi chú khám phá dùng chung (`context.md`, ≤ 120 dòng do 1 subagent `sonnet` Explore viết ở Bước 0.5) cho PM, BA và mọi worker dùng chung thay vì tự khám phá lại.
- Vai `merger` (`sonnet`) trong `delegation.md` và `flow.md`: tự kiểm diff, chạy lại targeted `Verify` và `merge --no-ff` ngoài context của PM.
- Hai chế độ invocation chuẩn hoá trong `pm-evolve/references/constitution.md`: model-invoked (≤ 260 ký tự) và user-invoked (`disable-model-invocation: true` + `agents/openai.yaml`).
- Gợi ý context hygiene (`/compact` tại ranh giới pha Gate 1 → Build) trên các run lớn.

### Changed

- **BREAKING:** bỏ ngoại lệ pane gốc kiêm BA dưới `pm-orca`; khôi phục ranh giới vai thuần túy (1 agent = 1 vai), `ba` chạy trên pane riêng (`agy` `auto-neon`) trước Gate 1 và đóng ngay sau Gate 1.
- **BREAKING:** chuyển thực thi từ Wave barrier sang **Frontier DAG** (`Depends on` làm chuẩn, `Wave` chỉ nhóm hiển thị); bỏ bước bắt worker viết file `.howl/dev/plans/<task>.md` khi brief đã chốt đủ thông tin.
- **BREAKING:** thay cross-review bắt buộc sau mỗi task bằng **1 lượt review 2 trục song song trên nhánh tích hợp** (`Spec` ∥ `Standards` + Fowler smells, ≤ 400 từ/trục) + 1 brief sửa gộp `REVIEW-FIX-01`, và chạy full test suite + C1 một lần ở Step 5 (`dev-review check`).
- **BREAKING:** đặt `disable-model-invocation: true` (+ `agents/openai.yaml`) cho `pm-init`, `pm-evolve`, `pm-bug-sync` để giảm always-loaded context load; `pm-orchestrate` kiểm tra skill cài đặt bằng đường dẫn file `SKILL.md` trên đĩa và truyền `file:` trong brief.
- Thống nhất tier `medium` = `sonnet` giữa `delegation.md` và `howls-orca/references/providers.md`; rút gọn `description` của `pm-orchestrate` và `pm-case-study` ≤ 240 ký tự.

## [7.1.1] - 2026-11-26

### Changed

- Executor `pm-orca` (howls-orca 1.0.0): worker chạy agy > codex bằng pane, rồi muse headless, cả ba hết quota mới chuyển subagent claude; pm-orca không còn vòng plan-only của worker.

## [7.1.0] - 2026-11-20

Sửa theo các lỗi gặp ở run ngày 19–20/11: Fable chạy việc thực thi, PM mở Chrome ngoài khi đang ở trong Orca, lọc thẳng trên bộ lọc chung của Google Sheet.

### Added

- Rule 13 của `pm-orchestrate`: khi Orca đang chạy, mọi trang web (app, tracker, sheet) mở bằng trình duyệt nhúng của Orca ở tab mới của riêng agent; không dùng trình duyệt ngoài (chrome-devtools MCP, extension Chrome, `open <url>`; Playwright chỉ khi brief hoặc `.howls-tester.json` ghi rõ).
- Rule 14 của `pm-orchestrate`: với sheet dùng chung (Google Sheets) không đổi bộ lọc hay sắp xếp chung; chỉ lọc trong chế độ xem bộ lọc của riêng mình (loại tạm thời là đủ) và đóng khi xong.

### Changed

- Bảng tier của `pm-orchestrate` (`references/delegation.md`): task `hard` giao cho subagent `opus` thay cho `fable`. Mọi lệnh `Agent` phải truyền `model` (bỏ trống là thừa kế model của phiên chính). `fable` không làm việc của Dev, Tester, DevOps (code, review, test, deploy); brief Tester dùng `sonnet`, DevOps theo dòng `medium`, BA dùng `opus` và chỉ run cỡ L mới dùng `fable`.
- Với executor `pm-orca`: pane chỉ chạy agy và codex; cả hai hết quota thì cùng brief đó chuyển cho subagent claude theo bảng tier, không mở pane claude.

## [7.0.0] - 2026-11-19

Sửa theo benchmark "Quản lý thành tích" ngày 18/11 (howls mất 97 phút mới tới Gate 1, plan vẫn chia theo tầng, 131 case blackbox không tìm ra lỗi nào).

### Changed

- **BREAKING:** run cỡ M / L hỏi mọi câu quyết định đã thấy ngay ở bước 0, cùng lượt với câu hỏi executor; trước đây chỉ hỏi quyết định làm đổi cỡ hoặc cách chia, phần còn lại chờ Gate 1. PM đọc code trước khi hỏi. Gate 1 chỉ còn câu hỏi phát sinh khi viết tài liệu.
- **BREAKING:** mức Tester mặc định theo rủi ro thay cho `normal`: `happy` là mặc định; `normal` khi SRS có máy trạng thái hoặc luồng duyệt, ma trận quyền, tiền hoặc dữ liệu không khôi phục được, đầu vào từ ngoài hệ thống; `carefully` chỉ khi người dùng yêu cầu. `level` trong `.howls-tester.json` vẫn thắng.
- **BREAKING:** với executor `pm-orca`, pane gốc giữ cả vai BA: tự viết SRS, design và phần thêm vào `DESIGN.md` bằng skill BA, không mở pane BA và không có vòng trả bản nháp. Bảng `## Roles` ghi ngoại lệ này; `pm-herdr` giữ pane BA.
- Với executor `subagents`, BA viết SRS và design từ câu trả lời ở bước 0: cỡ M một brief, cỡ L hai brief. PM trả bản nháp lại tối đa một lần, gộp một danh sách; phần còn mở thành câu hỏi Gate 1.
- Việc đo coverage ngoài cây của `dev-implement` không phải lý do dừng của worker (`delegation.md`).
- Trước Gate 1 PM kiểm từng dòng task: cột Files phải chạm đủ các tầng hành vi đi qua. Task một tầng phải ghi `layer-only: <lý do>` và được nêu ở khối Gate 1 (bullet **Tasks** mới); không có lý do thì cắt lại.
- Khối Gate 1 ghi mục SRS dẫn tới mức Tester cao hơn `happy`.

## [6.0.0] - 2026-11-18

Đợt hấp thu điểm mạnh từ bộ skill của Matt Pocock (sau benchmark N4 + N6 trên ecommune) và cô đọng: mỗi luật một chủ.

### Changed

- **BREAKING:** `dev-review check` phải xanh trên commit cuối của `feat/<slug>` trước Gate 2 ở mọi run, kể cả khi bật Tester (trước đây chỉ khi tắt Tester).
- **BREAKING:** mức `should` của review bị bỏ; ledger, Done report và ledger template ghi `review: block N · nit N`. `pm-herdr` (đóng băng) vẫn báo `should`, PM đếm là `block`.
- Task plan cắt theo lát dọc: mỗi task là một đường hẹp trọn qua mọi tầng, một hành vi quan sát được, một lệnh `Verify` (cột mới trong `plan.template.md`); brief dài hơn 30 dòng thì tách hai task. Task chỉ một tầng chỉ dành cho refactor cơ học rộng (mở rộng → chuyển → thu hẹp).
- Câu hỏi cho người dùng: sự kiện tra được thì agent tự tra; chỉ quyết định mới hỏi, đánh số, mỗi câu kèm `Recommended: <trả lời> — <lý do>`, viết sao cho "yes" là nhận đề xuất. Quyết định không đổi cỡ run hay cách chia task dồn về Gate 1; bỏ trống thì đề xuất thành `Ruling:`.
- `delegation.md` là chủ duy nhất của brief worker (khoá `Work`, `Sources`, `May edit`, `Verify`…), tier `easy | medium | hard` và bốn lý do dừng, cho mọi executor; hai mục Herdr và Orca gộp thành `## Pane executors`.
- Câu hỏi executor chỉ còn ở `flow.md` bước 0.7; `SKILL.md` bỏ mục "When to use" và phần tóm tắt luồng (đọc `flow.md`).
- `pm-case-study retro`: vi phạm máy kiểm được thì đề xuất một check (lệnh trong `.howl/config.yaml` hoặc bước CI qua `devops-pipeline`), không ghi thành case; case chỉ dành cho việc cần phán đoán.
- Luật viết skill (`constitution.md`): mô tả ≤ 450 ký tự, lệnh nằm ở `argument-hint`, thân bài không lặp mô tả, không ghi lịch sử trong skill. Skill dự án do `pm-evolve` sinh cũng theo trần 450 ký tự; `doctor` đọc lệnh từ cả `## Input / Output`.
- Mô tả của 5 skill rút từ ~800–1.020 xuống ≤ 450 ký tự.
- Một chủ cho từng luật: điều kiện retro (`retro.md`), cách đổi confidence và luật recall (`case-rules.md`), điều kiện ứng viên (`evolve.md`), đường dẫn cài skill dự án (`constitution.md` §C), kênh và luồng Jira (`jira.md`), mẫu `Ruling:` (`format.md`), thứ tự tìm lệnh (`dev-review` `check.md`).

### Removed

- Mục SOLID trong `principles.md` (kiểm tra mức code chuyển sang `dev-review` `review.md` mục D).
- Ghi chú lịch sử trong `handoff.md`.

### Fixed

- Bảng cỡ run tính cả lệnh / cờ CLI mới (S: không có; M: một lệnh hoặc cờ mới).
- Bản nháp trước Gate 1 nằm trên đĩa (`status: draft`), không còn mâu thuẫn với skill BA; run dừng trước Gate 1 được tiếp tục từ các bản nháp dù chưa có ledger.
- `format.md` có hình dạng khối `Gate 1` (Run · Documents · Team · Questions).
- Gate 1 đề xuất `tester: off` khi không có gì để test blackbox (thư viện, script, công cụ dev).
- Cổng changelog chấp nhận repo đánh version cho từng thay đổi: `dev-docs` trả bullet cho PM thay vì ghi `[Unreleased]`.

## [5.1.0] - 2026-11-13

### Added

- `playwright-mcp.sh`: tên profile không còn phụ thuộc thư mục đang đứng — lấy theo repo chính (giống nhau ở `<ROOT>`, `<ROOT>/.howl` và worktree trong `<ROOT>/.howl/.wt/`), ngoài git thì theo tên thư mục; `HOWL_PW_PROFILE` ghim tên profile cho tester chạy song song. `--self-check` kiểm thêm phần này.
- `pm-bug-sync` kênh `browser`: dùng trình duyệt nhúng của Orca trước khi `orca status --json` báo runtime chạy (profile riêng `howl-<dự án>`, không bao giờ dùng `default`), Playwright MCP là dự phòng; đăng nhập SSO/OTP vẫn do người dùng làm trong tab Orca.
- `pm-evolve`: không bao giờ chia sẻ bundle bằng `orca skills share` / `orca artifacts share` (tạo link công khai).

### Changed

- `pm-orca` là executor pane chính, bỏ nhãn thử nghiệm; điều kiện sẵn sàng thêm: pane gốc phải chạy claude. Gọi thẳng dev qua `pm-orca` không có SRS và task khó được trả về `pm-orchestrate` như `pm-herdr`.
- `pm-herdr` chuyển sang deprecated (chỉ sửa lỗi); câu hỏi executor ghi `pm-herdr (deprecated)`.
- `pm-orchestrate` bước 3.5: PM là người merge; `task base` = commit của `feat/<slug>` lúc PM giao brief.
- Định dạng batch bug trong `handoff.md` khớp với batch tester ghi thật: frontmatter `batch` / `created` / `checklist`, đường dẫn bằng chứng trong `testlog_dir`; tester đặt `fixed` khi bắt đầu `retest` rồi `verified` / `reopened` từng case.
- `pm-init`: wrapper Playwright là kênh trình duyệt dự phòng khi Orca không chạy; codex và agy nhận cùng server ở mức user từ `install.sh --playwright` của repo marketplace.
- `pm-evolve` nêu `pm-orca` cạnh `pm-herdr` ở mọi chỗ nói về executor; README: cài bằng `install.sh` từ marketplace GitHub.

### Fixed

- `playwright-mcp.sh`: đường chạy chính không còn chết với lỗi "npx: unbound variable" (phần tìm `npx` trước đây nằm trong `self_check`).
- `pm-orchestrate` bước 3.6: bỏ câu cũ "pane herdr đóng ngay khi vai xong" (cả hai executor đều giữ pane ấm).
- Mô tả skill `pm-orchestrate`, `pm-evolve`, `pm-bug-sync` rút xuống ≤ 1024 ký tự.

## [5.0.0] - 2026-11-12

### Changed

- **BREAKING:** `pm-orchestrate` bước 0.7 hỏi executor ở mọi run, mọi cỡ: `subagents`, `pm-herdr` hay `pm-orca`. Không còn tự chọn `pm-herdr` khi có `HERDR_ENV=1`, không còn coi `pm-orca` là opt-in; lựa chọn chưa sẵn sàng được liệt kê kèm lý do thiếu. Run resume giữ executor trong ledger.

## [4.1.0] - 2026-11-12

### Added

- `pm-orchestrate`: executor `pm-orca` (plugin howls-orca) — chạy mọi bước giao vai bằng terminal Orca. Opt-in: chỉ chọn khi user yêu cầu Orca, có skill `pm-orca` và `orca status --json` báo runtime chạy; không bao giờ tự chọn. Mặc định `pm-herdr` và fallback `subagents` không đổi.

## [4.0.2] - 2026-10-23

### Fixed

- `pm-orchestrate` flow step 0.7: herdr check pass → đổi tên pane hiện tại thành `pm - <provider> <model> - <account>` ngay, trước bước 1 (trước đây chỉ đổi ở Phase 0 của pm-herdr, sau Gate 1).

## [4.0.1] - 2026-10-14

### Fixed

- `playwright-mcp.sh`: MCP host khởi động thiếu PATH của nvm vẫn tìm được `npx` (lấy bản mới nhất trong `~/.nvm`), báo lỗi rõ khi không có.

## [4.0.0] - 2026-10-14

### Added

- `pm-init`: template `playwright-mcp.sh` — chép vào dự án `.howl/bin/playwright-mcp.sh` và thêm server `playwright` vào `.mcp.json` (merge, giữ server khác; chạy lại không đổi gì). Playwright MCP chạy trên profile Chrome bền theo dự án `~/.howl/playwright-profiles/<dự án>` (đổi gốc bằng `HOWL_PW_PROFILES`), phiên khác đang giữ thì dùng `<dự án>-2`, `-3`…; giữ đăng nhập giữa các lần chạy, không xoá profile; `--self-check` kiểm tra khoá. Cần khởi động lại Claude sau khi ghi `.mcp.json`.
- `pm-bug-sync pull [<JQL>]`: kéo bug Jira theo JQL (mặc định `jira.jql`) ra `.howl/pm/exports/jira-bugs-<ngày>.xlsx` và tạo batch bug mới `.howl/tester/batches/bug-NN.md` (Status `open`, Source `jira:<KEY>`, Evidence = link Jira), bỏ qua key đã có trong batch.
- `pm-bug-sync jira deployed [<KEY>...|all]`: chạy sau khi deploy, chuyển bug đã sửa sang `Resolved` + resolution `Done`.
- `export_bugs.py --from-jira <issues.json> [--batch-out <file>]`; xlsx thêm cột `Fix status`; `--self-check` kiểm cả pull.
- Định dạng batch fix: Status `wontdo` (không phải bug / không sửa, Root cause ghi lý do); bug batch thêm Status `wontdo`; `wontdo` không chặn vòng sửa lỗi và Gate 2, chỉ liệt kê.

### Changed

- **BREAKING:** `pm-bug-sync` kênh Jira mặc định là `browser` (`jira.channel: browser|mcp|rest`): Playwright mở `jira.base_url`, người dùng tự đăng nhập SSO + OTP trên cửa sổ, skill gọi REST v2 bằng phiên trong trình duyệt; không đọc/in mật khẩu, OTP, cookie. Jira Cloud đặt `channel: mcp` hoặc `rest`.
- **BREAKING:** `jira.status_map` dạng mới `{status, resolution}`; mặc định fix `fixed` → `Fixed`, `wontdo` → `Resolved` (Won't Do), `deployed` → `Resolved` (Done). Chuyển trạng thái kèm resolution, transition không có màn hình resolution thì đặt resolution bằng cập nhật issue.

## [3.2.0] - 2026-10-12

### Added

- README: cài bằng `npx skills add` cho claude, codex, agy (theo dự án và `-g` toàn máy), kèm cách tạo `~/.gemini/config/skills.json` để agy đọc `~/.agents/skills`.
- `pm-evolve doctor`: phát hiện skill dự án kiểu cũ (thư mục thật trong `.claude/skills/`) → đề nghị chuyển sang `.agents/skills/` + symlink (hỏi trước); báo symlink hỏng hoặc thiếu và sửa sau khi xác nhận.

### Changed

- `pm-evolve`: skill dự án (override, custom) cài bản gốc vào `<project>/.agents/skills/<tên>/` (codex, agy đọc trực tiếp) kèm symlink tương đối `.claude/skills/<tên>` → `../../.agents/skills/<tên>` cho Claude, cả hai commit vào git; `export`/`import`/`edit` dùng bản gốc, `import` tạo lại symlink. Dòng nạp override của skill core vẫn đọc `.claude/skills/<tên>-x-*` qua symlink.
- `pm-bug-sync` chạy độc lập không cần thư mục plugin: script ở `<SKILL_DIR>/scripts/export_bugs.py`; bỏ các link `../` ra ngoài thư mục skill (`pm-bug-sync`, `pm-evolve`, `pm-init`).
- Template `AGENTS.md` của `pm-init` ghi skill dự án ở `.agents/skills/` (symlink vào `.claude/skills/`).

## [3.1.0] - 2026-10-09

### Added

- `pm-evolve export` đóng gói kèm `.howl/ba/DESIGN.md` vào `design/DESIGN.md` của bundle (quét secret như skill/case; manifest ghi `design: yes | no`); `import` chép vào `.howl/ba/DESIGN.md` khi dự án chưa có, đã có thì giữ bản local (`--force` thay sau khi xem diff).

### Changed

- `pm-orchestrate`, `pm-init` (template AGENTS.md), `pm-evolve`: tham chiếu design UI ở `.howl/ba/DESIGN.md` (theo howls-ba 3.0.0).

## [3.0.0] - 2026-10-09

### Changed

- **BREAKING:** `pm-orchestrate` mặc định `executor: pm-herdr` cho mọi run (mọi cỡ, kể cả S), không hỏi; chỉ khi herdr không sẵn (thiếu `HERDR_ENV=1` hoặc chưa cài `pm-herdr`) mới báo thiếu gì và hỏi có dùng subagents không.

### Fixed

- `pm-orchestrate` không nhận ra herdr dù đã cài howls-herdr: bước 0.7 nay luôn chạy `printenv HERDR_ENV` và nhận skill `pm-herdr` cả khi có prefix plugin (`howls-herdr:pm-herdr`); không còn lặng lẽ chuyển sang subagents.

## [2.5.0] - 2026-10-09

### Added

- Skill `pm-init` (`context [<dir>]`): tạo khung `.howl/` còn thiếu (`pm/runs/done/INDEX.md`, `pm/study/index.md`), chèn block quản lý `<!-- howl:context -->` … `<!-- /howl:context -->` vào `AGENTS.md` (cách làm việc, ràng buộc repo, lưu ý chạy/kiểm tra, known pitfalls) và block `@AGENTS.md` vào `CLAUDE.md`; không đổi nội dung ngoài marker, hiện diff trước khi ghi, marker lệch thì dừng, chạy lại không đổi gì; đề nghị chuyển `## Pitfalls` cũ của `CLAUDE.md` vào block (hỏi trước).
- Template `pm-init/templates/AGENTS.template.md`.

### Changed

- `pm-case-study promote` ghi `- <Rule> (case <id>)` vào `## Known pitfalls` trong block `howl:context` của `AGENTS.md`; chưa có block thì vẫn ghi `## Pitfalls` của `CLAUDE.md` và gợi ý `pm-init context`.
- `pm-orchestrate`: bước 0 gợi ý `pm-init context` một lần khi repo chưa có block `howl:context`; feature có màn hình mới/đổi thì bước BA chạy thêm `ba-ui` (howls-ba) bổ sung vào `DESIGN.md` đúng phần feature dùng, duyệt ở Gate 1; thiếu `ba-ui` thì bỏ qua và ghi `fallback: ba-ui`.
- `pm-evolve`: bảng owner map thêm `pm-init` (pm) và `ba-ui` (ba).

## [2.4.0] - 2026-10-09

### Added

- `pm-evolve export [<name>...|all] [--to <dir>]`: đóng gói skill dự án đã cài (`*-x-*`) kèm case thành viên thành thư mục `.howl/pm/exports/skills-<yyyy-mm-dd>/` (`manifest.md`, `skills/`, `cases/`); quét secret/hostname trước khi ghi, không gồm draft.
- `pm-evolve import <bundle> [<name>...] [--force]`: kiểm từng skill như `doctor` với core ở dự án đích (`orphan`/`malformed name`/`role breach` bị chặn), hỏi `[Y/E/N]` rồi cài vào `.claude/skills/`; case chưa có được thêm với `status: evolved`, case trùng id giữ bản đích; không ghi đè skill đã có trừ `--force`.
- Reference `pm-evolve/references/share.md`.

## [2.3.0] - 2026-10-08

### Changed

- `pm-orchestrate`: `executor: subagents | pm-herdr` được chọn ngay sau sizing (bước 0) cho run M/L, trước bước 1, rồi Gate 1 xác nhận trong `## Team` và ghi vào ledger.
- `pm-herdr` là kênh thực thi cho mọi bước giao vai (BA từ bước 1, Dev/Tester/DevOps bước 3–4, docs, report): mỗi vai một pane, đóng khi vai xong việc.
- Cửa gọi thẳng dev của `pm-herdr` có thể trả task về `pm-orchestrate` (không có SRS và task khó) để chạy full flow.

### Removed

- Trường `battle: yes | no` trong mẫu task plan.

## [2.2.0] - 2026-10-07

### Added

- Skill `pm-bug-sync` (vai PM, chỉ chạy khi bạn yêu cầu):
  - `export [<slug>|all]`: gộp batch bug + batch fix (join theo số batch + `Testcase_ID`) thành `.howl/pm/exports/bugs-<yyyy-mm-dd>.xlsx` qua `scripts/export_bugs.py` (openpyxl; có `--json`, `--self-check`).
  - `jira [--dry-run]`: bug có `Source` = `jira:<KEY>` được chuyển trạng thái Jira theo `jira.status_map` (mặc định `fixed: In Review`, `verified: Done`, `reopened: Reopened`) và thêm comment (root cause, file sửa, regression test, evidence). In bảng dự kiến và hỏi xác nhận một lần trước khi ghi; bỏ qua khi Jira đã ở trạng thái đích. Atlassian MCP trước, không có thì REST v3 với `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`. Kết quả ghi vào `.howl/pm/exports/jira-sync-<yyyy-mm-dd>.md`.
- Batch bug (`pm-orchestrate/references/handoff.md`) có cột cuối `Source` (`-` hoặc `jira:<KEY>`), chỉ tester ghi theo brief/bạn; batch cũ thiếu cột vẫn hợp lệ (coi là `-`).

### Changed

- `pm-orchestrate`: bảng dispatch thêm dòng `bug export · Jira sync` → `pm-bug-sync`, chỉ khi bạn yêu cầu.

## [2.1.0] - 2026-10-07

### Added

- `pm-case-study`: case có thêm trường **Sweep**, là lệnh grep/SQL tìm chỗ khác dính cùng cơ chế lỗi (hoặc `none`). Case `bug`/`gotcha` bắt buộc có Sweep. Trigger của lỗi không có triệu chứng ghi rõ `no visible symptom`.

## [2.0.0] - 2026-10-07

### Changed

- **BREAKING:** đổi tên skill theo vai (`<vai>-<chức năng>`):

  | Cũ | Mới |
  |---|---|
  | `pm-hub` | `pm-orchestrate` |
  | `pm-study` | `pm-case-study` |

- **BREAKING:** `pm-orchestrate` điều phối 5 vai PM / BA / Dev / Tester / DevOps theo bảng `## Roles` (canonical): PM không viết SRS, design, code, test, deploy. Quy trình mới: recall → BA `ba-srs` + `ba-design` → PM chia task + đồ thị phụ thuộc → **Gate 1** (SRS + design + task plan + mức Tester `happy|normal|carefully` hoặc tắt + bật/tắt DevOps) → Dev, Tester, DevOps chạy song song → vòng batch bug/fix → **Gate 2** nghiệm thu (`tester-report`, không có Tester thì `dev-review`) → `dev-docs` → `devops-release` → prod chỉ khi bạn xác nhận → retro.
- **BREAKING:** tham chiếu skill vai khác theo tên mới: `ba-srs`, `ba-design`, `dev-codemap`, `dev-implement`, `dev-bugfix`, `dev-review`, `dev-docs`, `tester-testcase`, `tester-run`, `tester-evidence`, `tester-report`, `devops-*`, `pm-herdr` (thay `ba-spec`, `ba-test-cases`, `dev-learn`, `dev-architecture`, `dev-tdd`, `dev-debug`, `dev-verify`, `howls-herdr`).
- **BREAKING:** task plan do PM viết (task, tier, wave, phụ thuộc, file từ design, dòng SRS, khối `## Team`); cách code/test từng task do dev lập trong `dev-implement`. Ledger thêm `## Features` (`ready` cho tester) và `## Batches`, bước `0 recall … 6 release`.
- **BREAKING:** thiếu skill của một vai → hỏi bạn hoặc giao subagent đóng vai đó làm tối thiểu, ghi `fallback: <vai>`; PM không tự làm thay.
- Giao build + vòng batch cho team herdr: dòng `executor: pm-herdr` trong khối `## Team` của plan, duyệt ở Gate 1 (không gate thứ hai); hợp đồng (đầu vào, ghi ledger, khối `### Return — herdr <slug>`) chỉ nằm ở mục "pm-orchestrate contract" của `pm-herdr`. Ledger có `next:` bắt đầu bằng `herdr:` thì resume qua `pm-herdr`.
- `pm-case-study`: thêm trạng thái case `evolved`; done report của retro gợi ý `pm-evolve scan` khi có ứng viên.

### Added

- Skill `pm-evolve`: `scan` bài học lặp lại trong `.howl/pm/study/`, chọn vai + skill core sở hữu, giao vai đó soạn skill dự án — override `<core>-x-<slug>` hoặc custom `<vai>-x-<slug>` — nháp ở `.howl/<vai>/evolve/<tên>/SKILL.md`, bạn duyệt `[Y/E/N]` rồi cài vào `<project>/.claude/skills/`; `override`, `custom --role`, `edit`, `doctor` (sau nâng cấp core: applies / conflict / duplicate / orphan / stale citation / malformed name / role breach, quyết định keep / edit / delete từng dòng).
- Hiến pháp skill `pm-evolve/references/constitution.md`: quy tắc đặt tên (core `<vai>-<chức năng>`, vai `pm|ba|dev|tester|devops`; override `<core>-x-<slug>`; custom `<vai>-x-<slug>`), hình dạng skill, ranh giới vai khi nâng cấp, luật được bảo vệ.
- `pm-orchestrate/references/handoff.md`: định dạng duy nhất của batch bug `.howl/tester/batches/bug-NN.md` (`Testcase_ID | Severity | Title | Steps | Expected | Actual | Evidence path | Status`) và batch fix `.howl/dev/fixes/fix-NN.md` (`Testcase_ID | Root cause | Fix (files) | Regression unit test | Status`), luồng bàn giao qua PM.
- Mỗi skill core có dòng nạp override: có `.claude/skills/<tên>-x-*` thì đọc trước, luật trong đó thắng.

### Removed

- Template quick spec; `references/quick-dev.md` và `full-dev.md` gộp thành `references/flow.md`.

## [1.0.0] - 2026-10-06

### Added

- Skill `pm-hub`: nhận yêu cầu (tính năng, sửa bug, refactor), recall bài học, ước lượng cỡ S/M/L rồi chọn luồng one-shot / quick / full, lập plan trong Plan mode làm cổng duyệt (S: 3 dòng; M: quick spec + plan; L: spec + kiến trúc + plan), chia run lớn thành nhiều part, điều phối các pha `ba-spec`, `ba-test-cases`, `dev-learn`, `dev-architecture`, `dev-tdd`, `dev-debug`, `dev-verify`, `dev-docs`, `pm-study` (pha nào chưa cài thì làm tại chỗ theo phương án dự phòng ngắn), giao việc build cho subagent (hoặc `howls-herdr` khi có và `HERDR_ENV=1`), review bằng agent riêng có phân loại finding, một lượt lint/typecheck/build/test cuối run, báo cáo Done.
- Ledger run git-tracked ở `.howl/pm/runs/<slug>.md` (tiếp tục run bị gián đoạn, handoff, lưu trữ sang `.howl/pm/runs/done/`), plan ở `.howl/pm/plans/<slug>.md`, việc hoãn ở `.howl/pm/deferred.md`; template plan, quick spec, ledger.
- Skill `pm-study`: `recall` bài học trước run, `record` một lỗi vừa gặp, `retro` cuối run, `promote` bài học đã kiểm chứng thành dòng pitfall trong `CLAUDE.md` của dự án; lưu ở `.howl/pm/study/` (`index.md` + `cases/`).
