# howls-pm

Plugin Claude Code gồm **2 skill quản lý dự án** dùng cho mọi dự án, mọi tech stack: Claude đóng vai PM nhận yêu cầu, ước lượng cỡ việc, lập plan để bạn duyệt, điều phối các pha phân tích – thiết kế – test – build – review – tài liệu, giữ sổ theo dõi run trong git để tiếp tục khi bị gián đoạn, và tích luỹ bài học kinh nghiệm của dự án.

Dùng độc lập được; cài thêm **howls-ba** (spec, test case) và **howls-dev** (map codebase, kiến trúc, TDD, debug, verify, docs) thì `pm-hub` tự giao pha cho các skill đó, chưa cài thì làm tại chỗ theo phương án dự phòng ngắn.

## Skill

| Skill | Gọi khi nói | Việc |
|---|---|---|
| `pm-hub` | "làm tính năng …", "sửa bug này", "pm", "plan and build", "tiếp tục run" | Recall bài học → ước lượng cỡ S/M/L → plan trong Plan mode (cổng duyệt) → test case → build bằng subagent (test trước) → review bằng agent riêng → một lượt lint/typecheck/build/test → changelog → retro → báo cáo Done. Tiếp tục run dở từ ledger. |
| `pm-study` | "recall", "retro", "rút kinh nghiệm", "ghi lại bài học", "promote" | Nhắc lại tối đa 5 bài học liên quan trước run, ghi bài học sau lỗi, retro cuối run, đưa bài học đã kiểm chứng vào mục `## Pitfalls` của `CLAUDE.md` dự án. |

Cỡ việc: **S** sửa trong hàm/component có sẵn (plan 3 dòng) · **M** thêm một màn hình/endpoint, ≤5 file (quick spec + plan) · **L** module mới, luồng trạng thái, schema, nhiều module (spec + kiến trúc + plan).

Khi có skill `howls-herdr` và `HERDR_ENV=1`, `pm-hub` có thể giao phần build của run M/L cho team herdr thay vì subagent.

## Cài đặt

```bash
claude plugin marketplace add https://scm.howlpendragon.io.vn/howls-skills/howls-skills.git
claude plugin install howls-pm@howls-skills
```

Repo: https://scm.howlpendragon.io.vn/howls-skills/howls-pm.git

## File sinh ra trong dự án (`.howl/`, nên commit vào git)

```
.howl/pm/plans/<slug>.md        plan đã duyệt (kèm Parts, Code map khi chia part)
.howl/pm/runs/<slug>.md         ledger run đang chạy (trạng thái task, ruling, bằng chứng)
.howl/pm/runs/done/<slug>.md    ledger đã xong + INDEX.md
.howl/pm/deferred.md            việc hoãn: part sau, finding ngoài phạm vi
.howl/pm/study/index.md         danh mục bài học
.howl/pm/study/cases/<id>.md    từng bài học (Trigger, Root cause, Fix, Rule, Evidence)
```

Spec M/L ghi vào `.howl/ba/specs/<slug>.md`, test case vào `.howl/ba/test-cases/<slug>.md` (định dạng do howls-ba sở hữu). Lệnh lint/typecheck/build/test lấy từ `.howl/config.yaml` (khoá `commands`, xem README howls-dev) hoặc tự phát hiện từ repo.

## Cấu trúc

```
.claude-plugin/plugin.json         version nguồn
skills/pm-hub/SKILL.md             hub + references/ (quick-dev, full-dev, delegation, run-state, format, principles)
skills/pm-hub/templates/           plan, quick spec, run ledger
skills/pm-study/SKILL.md           kho bài học + references/ (case-rules, retro), templates/ (case, index)
```
