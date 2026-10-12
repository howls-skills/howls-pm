# howls-pm

Plugin Claude Code gồm **5 skill vai PM** cho mọi dự án, mọi tech stack: Claude làm PM nhận yêu cầu, ước lượng cỡ việc, để BA viết SRS + thiết kế, chia task, chạy 2 gate duyệt, điều phối Dev / Tester / DevOps chạy song song và chuyển batch bug/fix giữa các vai, giữ sổ theo dõi run trong git để tiếp tục khi bị gián đoạn, tích luỹ bài học, nâng cấp skill theo dự án, xuất danh sách bug và đồng bộ trạng thái bug lên Jira khi bạn yêu cầu.

PM không viết SRS, design, code, test hay deploy: việc của từng vai do plugin của vai đó làm — **howls-ba** (`ba-srs`, `ba-design`, `ba-ui`), **howls-dev** (`dev-codemap`, `dev-implement`, `dev-bugfix`, `dev-review`, `dev-docs`), **howls-tester** (`tester-testcase`, `tester-run`, `tester-evidence`, `tester-report`), **howls-devops** (`devops-pipeline`, `devops-deploy`, `devops-release`, `devops-monitor`). Thiếu plugin của vai nào thì PM hỏi bạn hoặc giao một subagent đóng vai đó làm tối thiểu, ghi `fallback: <vai>`. Bảng vai canonical: mục `## Roles` trong [skills/pm-orchestrate/SKILL.md](skills/pm-orchestrate/SKILL.md).

## Skill

| Skill | Gọi khi nói | Việc |
|---|---|---|
| `pm-orchestrate` | "làm tính năng …", "sửa bug này", "pm", "plan and build", "tiếp tục run" | Recall → cỡ S/M/L → BA viết SRS + design → PM chia task → **Gate 1** (SRS + design + task plan + mức Tester `happy/normal/carefully` + bật DevOps) → Dev, Tester, DevOps song song → vòng batch bug/fix → **Gate 2** nghiệm thu → docs, release, retro, báo cáo Done. |
| `pm-case-study` | "recall", "retro", "rút kinh nghiệm", "ghi lại bài học", "promote" | Nhắc lại tối đa 5 bài học trước run, ghi bài học sau lỗi, retro cuối run, đưa bài học đã kiểm chứng vào `## Known pitfalls` trong block `howl:context` của `AGENTS.md` dự án (chưa có block thì vào `## Pitfalls` của `CLAUDE.md`), gợi ý `pm-evolve scan`. |
| `pm-evolve` | "evolve", "tiến hoá", "nâng cấp skill dự án", "doctor", "export skill", "import skill" | Quét bài học lặp lại, giao vai sở hữu soạn skill dự án (`<core>-x-<slug>` override, `<vai>-x-<slug>` custom) ở `.howl/<vai>/evolve/`, bạn duyệt `[Y/E/N]` rồi cài vào `.agents/skills/` (bản gốc, git-tracked) kèm symlink `.claude/skills/<tên>`; `doctor` phát hiện skill dự án kiểu cũ (thư mục thật trong `.claude/skills/`) và đề nghị chuyển; `doctor` kiểm skill dự án sau khi nâng cấp core; `export` đóng gói skill dự án kèm case thành thư mục, `import` cài gói đó vào dự án khác (hoặc khôi phục) sau khi kiểm như `doctor`. Giữ hiến pháp đặt tên. |
| `pm-init` | "init project", "setup AGENTS.md", "pm-init context", "khởi tạo dự án" | `context [<dir>]`: tạo khung `.howl/` còn thiếu (không ghi đè), chèn block quản lý `<!-- howl:context -->` … `<!-- /howl:context -->` vào `AGENTS.md` (cách làm việc qua `pm-orchestrate`, ràng buộc repo, lưu ý chạy/kiểm tra, known pitfalls) và block `@AGENTS.md` vào `CLAUDE.md`; không đụng nội dung ngoài marker, hiện diff trước khi ghi, chạy lại không đổi gì. `pm-orchestrate` gợi ý lệnh này khi repo chưa có block. |
| `pm-bug-sync` | "export bug", "xuất danh sách bug", "sync jira", "cập nhật trạng thái bug lên Jira" | Chỉ chạy khi bạn yêu cầu. `export [<slug>\|all]`: gộp batch bug + fix thành `.howl/pm/exports/bugs-<ngày>.xlsx` (cần openpyxl). `jira [--dry-run]`: với bug có `Source` = `jira:<KEY>`, chuyển trạng thái Jira theo `jira.status_map` trong `.howl/config.yaml` và thêm comment; in bảng dự kiến, hỏi xác nhận một lần trước khi ghi. Dùng Atlassian MCP, không có thì REST với `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` từ biến môi trường. |

Cỡ việc: **S** sửa trong hàm/component có sẵn (luồng ngắn, plan 3 dòng) · **M** thêm một màn hình/endpoint, ≤5 file · **L** module mới, luồng trạng thái, schema, nhiều module.

Mặc định `executor: pm-herdr`: có `pm-herdr` (plugin howls-herdr) và `HERDR_ENV=1` thì mọi run (mọi cỡ) dùng herdr ngay sau bước sizing, không hỏi (Gate 1 xác nhận); thiếu một trong hai thì PM báo thiếu gì và hỏi có dùng subagents không: mọi bước giao vai (BA, Dev, Tester, DevOps, docs, report) chạy bằng pane Herdr, mỗi vai một pane, đóng khi vai xong việc; gọi thẳng dev qua `pm-herdr` mà không có SRS và task khó thì được trả về `pm-orchestrate` chạy full flow. Hợp đồng nằm ở mục "pm-orchestrate contract" trong SKILL.md của howls-herdr.

## Đặt tên skill (hiến pháp ở `pm-evolve/references/constitution.md`)

- Skill core: `<vai>-<chức năng>`, vai ∈ `pm | ba | dev | tester | devops`.
- Skill dự án: override `<skill core>-x-<slug>`, custom `<vai>-x-<slug>`; mỗi vai chỉ tạo/sửa skill của vai mình.
- Mỗi skill core đọc `.claude/skills/<tên>-x-*` trước (qua symlink tới `.agents/skills/`); luật trong đó thắng.

## Cài đặt

```bash
claude plugin marketplace add https://scm.howlpendragon.io.vn/howls-skills/howls-skills.git
claude plugin install howls-pm@howls-skills
```

### Cài bằng `npx skills` (claude, codex, agy)

```bash
# theo dự án: bản gốc ở .agents/skills/<tên>/, Claude dùng symlink .claude/skills/<tên>
npx skills add https://scm.howlpendragon.io.vn/howls-skills/howls-pm.git -a claude-code -a codex -a antigravity-cli -y
# toàn máy: bản gốc ở ~/.agents/skills/, symlink trong ~/.claude/skills và ~/.codex/skills
npx skills add https://scm.howlpendragon.io.vn/howls-skills/howls-pm.git -g -a claude-code -a codex -a antigravity-cli -y
```

agy (Antigravity CLI) không đọc skill toàn máy ở `~/.gemini/antigravity-cli/skills`; trỏ nó tới `~/.agents/skills` một lần:

```bash
mkdir -p ~/.gemini/config && printf '{"entries":[{"path":"%s/.agents/skills"}]}\n' "$HOME" > ~/.gemini/config/skills.json
```

Repo: https://scm.howlpendragon.io.vn/howls-skills/howls-pm.git

## File sinh ra trong dự án (`.howl/`, nên commit vào git)

```
AGENTS.md                       block howl:context (pm-init); CLAUDE.md chỉ import @AGENTS.md
ba/DESIGN.md                    design UI, chỉ ba-ui (howls-ba) ghi, lớn dần theo màn hình
.howl/pm/plans/<slug>.md        task plan (task, tier, wave, phụ thuộc, Team: tester/devops/executor)
.howl/pm/runs/<slug>.md         ledger run (task, feature ready, batch, ruling, bằng chứng)
.howl/pm/runs/done/<slug>.md    ledger đã xong + INDEX.md
.howl/pm/deferred.md            việc hoãn: part sau, finding ngoài phạm vi
.howl/pm/study/index.md         danh mục bài học
.howl/pm/study/cases/<id>.md    từng bài học (Trigger, Root cause, Fix, Rule, Evidence)
.howl/<vai>/evolve/<tên>/       bản nháp skill dự án chờ duyệt
.howl/pm/exports/               bugs-<ngày>.xlsx, jira-sync-<ngày>.md (pm-bug-sync)
```

Batch bàn giao (định dạng ở `pm-orchestrate/references/handoff.md`): bug `.howl/tester/batches/bug-NN.md` (cột cuối `Source`: `-` hoặc `jira:<KEY>`), fix `.howl/dev/fixes/fix-NN.md`. Lệnh lint/typecheck/build/test/coverage lấy từ `.howl/config.yaml` (`commands`) hoặc từ repo.

## Cấu trúc

```
.claude-plugin/plugin.json           version nguồn
skills/pm-orchestrate/SKILL.md       vai, quy trình, gate + references/ (flow, handoff, delegation, run-state, format, principles), templates/ (plan, ledger)
skills/pm-case-study/SKILL.md        kho bài học + references/ (case-rules, retro), templates/ (case, index)
skills/pm-evolve/SKILL.md            skill dự án + references/ (constitution, evolve, doctor, share), templates/ (project-skill)
skills/pm-init/SKILL.md              block AGENTS.md + import CLAUDE.md + templates/ (AGENTS)
skills/pm-bug-sync/SKILL.md          xuất bug + đồng bộ Jira + references/ (jira), scripts/ (export_bugs.py)
```
