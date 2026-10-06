# howls-pm

Plugin Claude Code độc lập (2 skill trong `skills/`: `pm-hub`, `pm-study`); marketplace `howls-skills` ở repo riêng: https://scm.howlpendragon.io.vn/howls-skills/howls-skills.git.

## Nguồn version

- `.claude-plugin/plugin.json` → `version`.
- Sau khi release: sync `version` của entry `howls-pm` trong `.claude-plugin/marketplace.json` của repo marketplace.

## Quy tắc bump version + changelog (bắt buộc)

- Mọi commit sửa nội dung ⇒ cùng commit đó nâng version + thêm mục `CHANGELOG.md`. Không bump khi chỉ sửa `CLAUDE.md`, `.gitignore`.
- Semver: patch = fix, docs, refactor không đổi hành vi; minor = thêm skill/reference/template/tính năng, đổi hành vi tương thích ngược; major = đổi tên skill, đường dẫn `.howl/`, định dạng ledger/case/index, hành vi mặc định.
- Nhiều thay đổi một commit ⇒ lấy mức cao nhất, bump một lần.
- Mục changelog: `## [x.y.z] - YYYY-MM-DD` (ngày hôm nay, ISO), nhóm `### Added / Changed / Fixed / Removed`, mỗi dòng nói việc gì thay đổi cho người dùng.
- Không có smoke test (plugin chỉ gồm Markdown); trước khi commit kiểm tra link tương đối giữa các file còn đúng.
- Sau khi commit: `git tag v<version>`.
- Commit message theo Conventional Commits, tiếng Việt.

## Quy ước

- Nội dung SKILL.md, reference, template: tiếng Anh. README, CHANGELOG, CLAUDE.md: tiếng Việt.
- `SKILL.md` ≤ 200 dòng; chi tiết vào `references/`, mẫu vào `templates/`.
- Không ghi tên dự án, URL, tên người, đường dẫn máy cụ thể, tech stack cụ thể vào skill: lệnh và cấu trúc lấy từ repo của người dùng hoặc `.howl/config.yaml`.
- Tên skill cố định, plugin khác tham chiếu theo tên: `pm-hub`, `pm-study` (howls-pm); `ba-spec`, `ba-test-cases` (howls-ba); `dev-learn`, `dev-architecture`, `dev-tdd`, `dev-debug`, `dev-verify`, `dev-docs` (howls-dev).
- Một quy tắc chỉ nằm ở một skill; nơi khác link theo tên skill.
