---
name: ieee-xplore
description: 用户要求检索论文、找文献、查被引次数、按题名或 DOI 找原文、下载论文 PDF 时自动使用。支持 Google Scholar（谷歌学术、Google 学术、SerpApi）、IEEE Xplore 和订阅机构全文访问。无需用户说出数据库或技能名。仅润色或整理已有材料且不需要检索时跳过。用户限定来源时只使用指定来源。
---

# Google 学术与 IEEE 论文检索下载

以本文件所在目录为 SKILL。仅要求检索时交付文献清单，要求下载时再保存并核验全文。已给出原文链接可直接访问。

## 默认检索

- 一般找论文时直接运行 `python3 "$SKILL/scripts/literature.py" '检索词' --limit 10`。默认仅通过 SerpApi 检索 Google Scholar。对筛选出的 IEEE 论文按需补查摘要、DOI 或全文。用户要求联合检索或需要系统查全 IEEE 文献时使用 --source both。根据主题选用中英文关键词。精确短语保留内层双引号。--limit 是每个来源的数量（1–20），--start 从 1 开始。按需翻页，避免浪费额度。
- 仅查谷歌学术、被引次数或明显不属于 IEEE 范围的主题，用 --source scholar。仅查 IEEE 用 --source ieee。指定其他数据库时遵循用户范围。已知 IEEE 文章号、DOI 或题名需补元数据时运行 `python3 "$SKILL/scripts/search.py" '标识符' --field doi`，可换 article_number 或 article_title。去掉 DOI 网址前缀。IEEE 开放获取筛选用 --oa。
- 查看 counts、errors 和 articles。单库失败时保留另一库结果，说明覆盖范围，按需改用对应的网页检索。429 时停止该来源 API 请求。程序按 DOI 或 IEEE 文章号合并，其余按题名、作者、年份人工复核，区分预印本和正式版。被引次数注明来源及检索日期。snippet 是检索片段，摘要和全文需分别核实。
- 密钥优先读取 SERPAPI_KEY 和 IEEE_API_KEY，其次读取本目录 .serpapi-key 和 .ieee-api-key。IEEE 另支持 macOS 钥匙串。严禁输出密钥、完整请求地址、认证参数或 Cookie，打包或分享时排除两个凭据文件。

## 获取原版 PDF

Google 学术结果中的 pdf_candidates 仅作候选。非 IEEE 论文从出版商或合法开放仓库获取，核对版本、题名、作者及 DOI，用下方第 4 步核验并按题名保存。IEEE 论文按下列流程处理，LOCKED 仍可尝试学校订阅。


1. 先检查交付目录是否已有匹配文件。使用用户现有 Chrome 会话访问文章页，点击 PDF。若出现登录框，在 Institutional Sign In 中选择用户所属机构。
2. 仅在核实为所属机构官方 HTTPS 认证页后使用已授权的浏览器自动填充。优先复用会话。需要本人验证时保留从论文跳转的标签页，请用户在该页完成验证。不要保存密码或动态口令。回到 IEEE 后核对 Access provided by 所列机构 和全文权限。不得代购或绕过访问控制。
3. 再点 PDF。浏览器直接打开文件时使用 tab.content.export()。若 stamp.jsp 为网页容器，读取当前可见 PDF iframe 的 src，核对为 IEEE 官方 HTTPS 地址，在同一会话打开后导出。直接下载时使用浏览器下载事件取得路径。不要把 HTML 或 XML 改名为 PDF。
4. 在 Mac 上执行 `swift "$SKILL/scripts/verify.swift" "文件路径" "文章号或DOI"`。若标识未匹配，查看首页确认题名和作者，扫描件需目视核验。核验通过后保存到用户指定目录或当前工作目录，默认 IEEE-文章号.pdf，避免覆盖同名文件。返回本地链接、页数和 DOI。逐篇说明失败原因。无权限时可查合法开放版本，标注版本差异。

其他平台可用 pdfinfo 和 pdftotext 核验页数、题名及 DOI。没有可用的浏览器工具时提供出版社链接，并说明尚未下载。
