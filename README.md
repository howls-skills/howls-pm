# howls-pm

Plugin Claude Code gồm **5 skill vai PM** cho mọi dự án, mọi tech stack: Claude làm PM nhận yêu cầu, ước lượng cỡ việc, để BA viết SRS + thiết kế, chia task, chạy 2 gate duyệt, điều phối Dev / Tester / DevOps chạy song song và chuyển batch bug/fix giữa các vai, giữ sổ theo dõi run trong git để tiếp tục khi bị gián đoạn, tích luỹ bài học, nâng cấp skill theo dự án, xuất danh sách bug và đồng bộ trạng thái bug lên Jira khi bạn yêu cầu.

PM không viết SRS, design, `DESIGN.md`, code, test hay deploy: việc của từng vai do plugin của vai đó làm — **howls-ba** (`ba-srs`, `ba-design`, `ba-ui`), **howls-dev** (`dev-codemap`, `dev-implement`, `dev-bugfix`, `dev-review`, `dev-docs`), **howls-tester** (`tester-testcase`, `tester-run`, `tester-evidence`, `tester-report`), **howls-devops** (`devops-pipeline`, `devops-deploy`, `devops-release`, `devops-monitor`). Thiếu plugin của vai nào thì PM hỏi bạn hoặc giao một subagent đóng vai đó làm tối thiểu, ghi `fallback: <vai>`. Bảng vai canonical: mục `## Roles` trong [skills/pm-orchestrate/SKILL.md](skills/pm-orchestrate/SKILL.md).

## Skill

| Skill | Gọi khi nói | Việc |
|---|---|---|
| `pm-orchestrate` | "làm tính năng …", "sửa bug này", "pm", "plan and build", "tiếp tục run" | Recall → cỡ S/M/L → hỏi các quyết định (kèm đề xuất) cùng câu hỏi executor → BA viết SRS + design → PM chia task lát dọc → **Gate 1** (SRS + design + task plan + mức Tester `happy/normal/carefully` theo rủi ro + bật DevOps) → Dev, Tester, DevOps song song → vòng batch bug/fix → cập nhật tài liệu và changelog (`dev-docs sync`, `wiki.mjs check` phải đạt) → **Gate 2** nghiệm thu (kèm quyết định ngoài yêu cầu) → báo cáo run HTML `.howl/pm/reports/<slug>.html` (viết trước Gate 1, bổ sung nghiệm thu và ảnh chụp ở Gate 2) → release, retro, báo cáo `### Done` (bắt buộc). |
| `pm-case-study` | "recall", "retro", "rút kinh nghiệm", "ghi lại bài học", "promote" | Nhắc lại tối đa 5 bài học trước run, ghi bài học sau lỗi, retro cuối run, đưa bài học đã kiểm chứng vào `## Known pitfalls` trong block `howl:context` của `AGENTS.md` dự án (chưa có block thì vào `## Pitfalls` của `CLAUDE.md`), gợi ý `pm-evolve scan`. |
| `pm-evolve` | "evolve", "tiến hoá", "nâng cấp skill dự án", "probe", "chạy thử skill", "doctor", "export skill", "import skill" | Quét bài học lặp lại, giao vai sở hữu soạn skill dự án (`<core>-x-<slug>` override, `<vai>-x-<slug>` custom) ở `.howl/<vai>/evolve/`, bạn duyệt `[Y/E/N]` rồi cài vào `.agents/skills/` (bản gốc, git-tracked) kèm symlink `.claude/skills/<tên>`; `probe` chạy thử skill trên tối đa 2 task cũ, một bên có skill và một bên không, rồi in kết luận `helps`, `no difference` hoặc `worse` để bạn tham khảo trước khi duyệt; `doctor` phát hiện skill dự án kiểu cũ (thư mục thật trong `.claude/skills/`) và đề nghị chuyển; `doctor` kiểm skill dự án sau khi nâng cấp core; `export` đóng gói skill dự án kèm case thành thư mục, `import` cài gói đó vào dự án khác (hoặc khôi phục) sau khi kiểm như `doctor`. Giữ hiến pháp đặt tên. |
| `pm-init` | "init project", "setup AGENTS.md", "pm-init context", "khởi tạo dự án" | `context [<dir>]`: tạo khung `.howl/` còn thiếu (không ghi đè), chèn block quản lý `<!-- howl:context -->` … `<!-- /howl:context -->` vào `AGENTS.md` (cách làm việc qua `pm-orchestrate`, ràng buộc repo, lưu ý chạy/kiểm tra, known pitfalls) và block `@AGENTS.md` vào `CLAUDE.md`; không đụng nội dung ngoài marker, hiện diff trước khi ghi, chạy lại không đổi gì; cài wrapper Playwright MCP `.howl/bin/playwright-mcp.sh` và thêm server `playwright` vào `.mcp.json` dự án (giữ nguyên server khác). `pm-orchestrate` gợi ý lệnh này khi repo chưa có block. Cuối cùng skill hỏi bạn có muốn cài hook `pre-commit` hay không; hook chặn commit khi code đổi mà changelog hoặc tài liệu chưa cập nhật. |
| `pm-bug-sync` | "export bug", "xuất danh sách bug", "pull bug jira", "kéo bug từ jira", "sync jira", "cập nhật trạng thái bug lên Jira" | Chỉ chạy khi bạn yêu cầu. `export [<slug>\|all]`: gộp batch bug + fix thành `.howl/pm/exports/bugs-<ngày>.xlsx` (cần openpyxl). `pull [<JQL>]`: kéo bug Jira theo JQL (mặc định `jira.jql`) ra `jira-bugs-<ngày>.xlsx` và một batch bug mới `bug-NN.md` (Source `jira:<KEY>`, bỏ qua key đã có) để dev sửa. `jira [--dry-run]`: fix `fixed` → Jira `Fixed`, fix `wontdo` → `Resolved` + resolution `Won't Do`, kèm comment. `jira deployed [<KEY>...\|all]`: chạy sau khi deploy, bug đã sửa → `Resolved` + resolution `Done`. In bảng dự kiến, hỏi xác nhận một lần trước khi ghi. Kênh mặc định `browser` (Jira Server/DC đăng nhập SSO + OTP): mở Chrome qua Playwright, bạn tự đăng nhập và nhập OTP, skill gọi REST v2 bằng phiên trong trình duyệt; Jira Cloud dùng `channel: mcp` (Atlassian MCP) hoặc `rest` (`JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`). |

Cấu hình Jira trong `.howl/config.yaml`:

```yaml
jira:
  channel: browser            # browser (mặc định) | mcp | rest
  base_url: https://jira.example.local
  jql: project = ABC AND issuetype = Bug AND status in (Open, Reopened)
  status_map:
    fixed:    {status: Fixed}
    wontdo:   {status: Resolved, resolution: "Won't Do"}
    deployed: {status: Resolved, resolution: Done}
```

Playwright theo dự án (chỉ dùng khi brief của PM hoặc khoá `browser` trong `.howls-tester.json` ghi rõ; mặc định là trình duyệt nhúng của Orca): `pm-init` cài `.howl/bin/playwright-mcp.sh`, chạy Playwright MCP trên profile Chrome bền `~/.howl/playwright-profiles/<tên dự án>` (đổi gốc bằng `HOWL_PW_PROFILES`, ghim tên bằng `HOWL_PW_PROFILE`; tên dự án lấy theo repo chính nên worktree dùng chung profile); phiên khác đang giữ thì dùng `<tên dự án>-2`, `-3`…; giữ đăng nhập giữa các lần chạy, không bao giờ xoá profile. Sau khi `pm-init` ghi `.mcp.json` cần khởi động lại Claude. Kiểm tra khoá profile: `bash .howl/bin/playwright-mcp.sh --self-check`.

Cỡ việc: **S** sửa trong hàm/component có sẵn (luồng ngắn, plan 3 dòng) · **M** thêm một màn hình/endpoint, ≤5 file · **L** module mới, luồng trạng thái, schema, nhiều module.

Executor: mỗi run (mọi cỡ) PM hỏi một câu ngay sau bước sizing — `subagents`, `pm-orca` (plugin howls-orca, executor chính, cần repo git, app Orca đang chạy và pane gốc chạy claude) hay `pm-herdr` (plugin howls-herdr, **deprecated**: chỉ sửa lỗi, nên dùng `pm-orca`; cần `HERDR_ENV=1`); lựa chọn chưa sẵn sàng được nêu kèm lý do, PM không tự chọn và không fallback im lặng (Gate 1 xác nhận lại). Với `pm-orca`: **BA chạy trên pane `ba` (`agy` model `auto-neon`) trước Gate 1 rồi đóng ngay sau Gate 1**; Dev / Tester / DevOps chạy theo Frontier DAG trên pane agy / codex hoặc muse headless (cả ba hết quota mới chuyển subagent claude); script **`merge.sh`** của howls-orca kiểm scope, chạy lại targeted test và merge (không dùng subagent verify & merge); cuối nhánh chạy 1 lượt review 2 trục song song (`Spec` ∥ `Standards`). Các skill tiện ích (`pm-init`, `pm-evolve`, `pm-bug-sync`) đặt `disable-model-invocation: true` để giảm tải context thường trực. Hợp đồng nằm ở mục "Called by pm-orchestrate" trong SKILL.md của howls-orca.

## Đặt tên skill (hiến pháp ở `pm-evolve/references/constitution.md`)

- Skill core: `<vai>-<chức năng>`, vai ∈ `pm | ba | dev | tester | devops`.
- Skill dự án: override `<skill core>-x-<slug>`, custom `<vai>-x-<slug>`; mỗi vai chỉ tạo/sửa skill của vai mình.
- Mỗi skill core đọc `.claude/skills/<tên>-x-*` trước (qua symlink tới `.agents/skills/`); luật trong đó thắng.

## Cài đặt

```bash
# cài skill cho claude, codex, agy bằng install.sh của repo marketplace (cờ xem README marketplace)
git clone https://github.com/howls-skills/howls-skills-marketplace.git && cd howls-skills-marketplace
./install.sh
# thêm Playwright MCP mức user cho codex và agy (wrapper ở ~/.howl/bin/playwright-mcp.sh)
./install.sh --playwright
# hoặc chỉ plugin Claude Code
claude plugin marketplace add https://github.com/howls-skills/howls-skills-marketplace.git
claude plugin install howls-pm@howls-skills
```

Marketplace: https://github.com/howls-skills/howls-skills-marketplace.

Script `pm-orchestrate/scripts/check_batch.py` và `pm-bug-sync/scripts/export_bugs.py` cần skill thư viện **howls-lib** (`batch_table.py`): cài cùng thư mục skill (`~/.agents/skills/howls-lib`) hoặc đặt `HOWLS_LIB=<thư mục scripts của howls-lib>`; thiếu thì script báo lỗi rõ và thoát mã 2.

agy (Antigravity CLI) không đọc skill toàn máy ở `~/.gemini/antigravity-cli/skills`; trỏ nó tới `~/.agents/skills` một lần:

```bash
mkdir -p ~/.gemini/config && printf '{"entries":[{"path":"%s/.agents/skills"}]}\n' "$HOME" > ~/.gemini/config/skills.json
```

Repo: https://github.com/howls-skills/howls-pm
## File sinh ra trong dự án (`.howl/`, nên commit vào git)

```
AGENTS.md                       block howl:context (pm-init); CLAUDE.md chỉ import @AGENTS.md
ba/DESIGN.md                    design UI, chỉ ba-ui (howls-ba) ghi, lớn dần theo màn hình
.howl/pm/plans/<slug>.md        task plan (task, tier, wave, phụ thuộc, Team: tester/devops/executor)
.howl/pm/runs/<slug>.md         ledger run (task, feature ready, batch, ruling, bằng chứng)
.howl/pm/runs/done/<slug>.md    ledger đã xong + INDEX.md
.howl/pm/reports/<slug>.html    báo cáo run cho người đọc: mục tiêu, sơ đồ task, nghiệm thu; ảnh ở <slug>.assets/
.howl/pm/deferred.md            việc hoãn: part sau, finding ngoài phạm vi
.howl/pm/study/index.md         danh mục bài học
.howl/pm/study/cases/<id>.md    từng bài học (Trigger, Root cause, Fix, Rule, Evidence)
.howl/<vai>/evolve/<tên>/       bản nháp skill dự án chờ duyệt
.howl/pm/exports/               bugs-<ngày>.xlsx, jira-bugs-<ngày>.xlsx, jira-issues-<ngày>.json, jira-sync-<ngày>.md (pm-bug-sync)
.howl/bin/playwright-mcp.sh     wrapper Playwright MCP, profile Chrome theo dự án (pm-init; .mcp.json trỏ tới)
```

Batch bàn giao (định dạng ở `pm-orchestrate/references/handoff.md`): bug `.howl/tester/batches/bug-NN.md` (cột cuối `Source`: `-` hoặc `jira:<KEY>`), fix `.howl/dev/fixes/fix-NN.md` (Status `fixed` hoặc `wontdo` — không phải bug / không sửa, ghi lý do ở Root cause; `wontdo` không chặn Gate 2). Lệnh lint/typecheck/build/test/coverage lấy từ `.howl/config.yaml` (`commands`) hoặc từ repo.

## Cấu trúc

Script của `pm-init`, `pm-case-study promote` và `pm-evolve doctor` cần skill thư viện `howls-lib` (`splice-marker.mjs`, `find-skill.sh`) cài cạnh các skill (hoặc đặt `HOWLS_LIB`); `set_status.sh` và `run_scan.sh` của `pm-orchestrate` cũng cần `html-doc.mjs` khi gặp tài liệu `.html`; mọi script có `--self-check`.

```
.claude-plugin/plugin.json           version nguồn
skills/pm-orchestrate/SKILL.md       vai, quy trình, gate + references/ (flow, handoff, delegation, run-state, format, principles), templates/ (plan, ledger, report), scripts/ (run_scan, resume_check, set_status, check_batch, archive_run)
skills/pm-case-study/SKILL.md        kho bài học + references/ (case-rules, retro), templates/ (case, index), scripts/ (study.py)
skills/pm-evolve/SKILL.md            skill dự án + references/ (constitution, evolve, probe, doctor, share), templates/ (project-skill), scripts/ (doctor.py, install_skill.sh)
skills/pm-init/SKILL.md              block AGENTS.md + import CLAUDE.md + templates/ (AGENTS, playwright-mcp.sh), scripts/ (init_context.py)
skills/pm-bug-sync/SKILL.md          xuất bug, kéo bug Jira, đồng bộ trạng thái Jira + references/ (jira), scripts/ (export_bugs.py)
```
