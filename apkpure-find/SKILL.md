---
name: apkpure-find
description: Find old APKPure Android game versions by keyword and report whether pre-2020 versions visibly show armeabi-v7a architecture. Use when the user asks to search APKPure/APK games by keyword, category, or game name and wants a table of APKPure results filtered by release date before 2020 and ABI/architecture such as armeabi-v7a, especially when browser access, Cloudflare verification, historical versions, or XLSX output are involved.
---

# APKPure Find

## Purpose

Find APKPure game results for a keyword and classify each candidate as:

- `符合条件`: a visible APKPure version is before `2020-01-01` and the version/download page explicitly shows `armeabi-v7a`.
- `不符合`: visible APKPure history shows no pre-2020 version, or the result is not an APK game.
- `待确认`: APKPure blocks/loads slowly, history is hidden behind `更多`, ABI is missing, or only partial browser verification was possible.

Never download APK files unless the user explicitly asks. By default, trust only visible APKPure page fields.

## Workflow

1. Use the Browser plugin for APKPure pages.
   - If Cloudflare or `正在进行安全验证` appears, show the browser and ask the user to complete verification.
   - Do not bypass CAPTCHA or security checks.
2. Open `https://apkpure.com/cn/search?q=<keyword>&t=game`.
3. Extract up to the visible search results that look like game/app detail URLs.
   - Exclude APKPure installer (`/apkpure/com.apkpure.aegon`) and obvious non-games if the task is APK games only.
4. For each candidate, open `<game-url>/versions`.
   - Record visible historical versions, dates, package type, and download links.
   - If only recent versions are visible and a `更多` button exists but cannot be expanded reliably, mark `待确认` unless enough visible evidence proves `不符合`.
5. For any visible version before `2020-01-01`, open its `/download/<version>` page and look for architecture fields.
   - Accept `armeabi-v7a`, `armeabi-v7a,x86`, or `armeabi-v7a, x86` as matching.
   - Treat blank architecture or `universal` as `待确认`, not `符合条件`.
6. Generate an XLSX with sheets `符合条件`, `不符合`, and `待确认`.

## Output Columns

Use these columns in order:

`关键字`, `游戏名`, `游戏链接`, `版本号`, `发布日期`, `ABI/架构`, `版本页链接`, `判断结果`, `原因`, `备注`

Save deliverables under the workspace `outputs/` folder. Use `scripts/write_apkpure_xlsx.py` when you have row data and need a consistent workbook.

## Practical Notes

- APKPure pages can load slowly. Prefer one target page at a time over large parallel browser batches.
- Browser `goto` may time out even when the page has loaded; reconnect and inspect the current tab before retrying.
- Search result text often includes developer names and ratings. Clean names when possible, but preserving the visible text is acceptable.
- Do not label unknown results as `不符合` merely because automation timed out. Use `待确认` with a clear reason.
- If the user gives another keyword after a prior run, reuse the same workflow and produce a new XLSX named like `apkpure_<keyword>_browser.xlsx`.
