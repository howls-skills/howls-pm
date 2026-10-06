# Changelog

Format theo [Keep a Changelog](https://keepachangelog.com), version theo [Semantic Versioning](https://semver.org).

## [1.0.0] - 2026-10-06

### Added

- Skill `pm-hub`: nhận yêu cầu (tính năng, sửa bug, refactor), recall bài học, ước lượng cỡ S/M/L rồi chọn luồng one-shot / quick / full, lập plan trong Plan mode làm cổng duyệt (S: 3 dòng; M: quick spec + plan; L: spec + kiến trúc + plan), chia run lớn thành nhiều part, điều phối các pha `ba-spec`, `ba-test-cases`, `dev-learn`, `dev-architecture`, `dev-tdd`, `dev-debug`, `dev-verify`, `dev-docs`, `pm-study` (pha nào chưa cài thì làm tại chỗ theo phương án dự phòng ngắn), giao việc build cho subagent (hoặc `howls-herdr` khi có và `HERDR_ENV=1`), review bằng agent riêng có phân loại finding, một lượt lint/typecheck/build/test cuối run, báo cáo Done.
- Ledger run git-tracked ở `.howl/pm/runs/<slug>.md` (tiếp tục run bị gián đoạn, handoff, lưu trữ sang `.howl/pm/runs/done/`), plan ở `.howl/pm/plans/<slug>.md`, việc hoãn ở `.howl/pm/deferred.md`; template plan, quick spec, ledger.
- Skill `pm-study`: `recall` bài học trước run, `record` một lỗi vừa gặp, `retro` cuối run, `promote` bài học đã kiểm chứng thành dòng pitfall trong `CLAUDE.md` của dự án; lưu ở `.howl/pm/study/` (`index.md` + `cases/`).
