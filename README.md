# Google Scholar + IEEE Xplore

一个用于论文检索和全文获取的 Codex Skill。默认通过 SerpApi 检索 Google 学术，再按需从 IEEE Xplore 补充 DOI、摘要和出版信息。

> 帮我查找多相机三维数字图像相关法的论文，列出被引次数，并核对 IEEE 论文的 DOI。

## 安装

需要 Python 3.9+ 和 curl。将仓库克隆到个人技能目录，在新会话中使用。已有同名技能时，请先备份自己的配置。

```bash
git clone https://github.com/Ostrich0119/paper-search-skill.git "${CODEX_HOME:-$HOME/.codex}/skills/ieee-xplore"
```

在运行 Codex 的环境中配置所需的密钥。仅使用单一来源时只需配置对应的密钥。

| 来源 | 环境变量 | 申请与文档 |
| --- | --- | --- |
| Google 学术 | SERPAPI_KEY | [SerpApi Google Scholar](https://serpapi.com/google-scholar-api) |
| IEEE Xplore | IEEE_API_KEY | [IEEE Developer Portal](https://developer.ieee.org/) |

也可在技能根目录分别创建只含密钥的 `.serpapi-key` 和 `.ieee-api-key`，将权限设为 600。不要上传或分享凭据。检索词会发送给选定的平台，调用可能消耗账户额度。

## 使用

直接用自然语言描述检索需求，或输入 `$ieee-xplore` 指定技能。也可在仓库根目录运行以下命令。

```bash
# 默认只查询 Google 学术
python3 scripts/literature.py '3D digital image correlation' --limit 5

# 两个来源各查 5 条，按 DOI 或 IEEE 文章号去重
python3 scripts/literature.py 'MultiDIC' --source both --limit 5

# 只查 IEEE，或根据 DOI 获取元数据
python3 scripts/literature.py 'MultiDIC' --source ieee
python3 scripts/search.py '10.1109/ACCESS.2018.2843725' --field doi
```

联合检索返回 JSON。查看 counts 确认各来源的原始条数，查看 errors 识别部分失败，articles 为合并后的记录。缺少共同标识符时需人工核对题名和年份。Google 学术的 snippet 是检索片段，被引次数随时间变化。

## 全文获取

命令行脚本只检索元数据及候选链接。需要下载时，技能通过可用的浏览器工具访问开放版本或用户已有的机构订阅。请自行完成必要的身份验证。macOS 可用 Swift 和 PDFKit 检查文件页数及文章标识。

```bash
swift scripts/verify.swift paper.pdf 10.1109/ACCESS.2018.2843725
```

标识未匹配时需核对首页。扫描版 PDF 可能没有可搜索的文字层。
