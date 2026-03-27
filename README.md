# bilibili-skill

中文说明在前。English version: [README.en.md](README.en.md)

`bilibili-skill` 是一个单技能仓库，里面提供了一个可直接放进 Codex skills 目录的技能：

- 技能目录：`bilibili-download/`
- 技能名：`$bilibili-download`
- 核心下载器：[`BBDown`](https://github.com/nilaoda/BBDown)

这个技能覆盖 `BBDown` 的常见主功能：

- 下载字幕
- 下载视频
- 下载音频
- 下载封面
- 下载弹幕
- 解析合集/系列/列表信息

但它的默认推荐方向是：**优先下字幕，尤其是转成 `txt`，方便 AI 后续理解、检索、摘要和问答。**

## 为什么这个技能优先推荐字幕

当用户真正想做的是这些事情时：

- 总结一个 B 站视频
- 抽取观点、关键词、时间线
- 做知识库、RAG、搜索
- 让 AI 读一个系列视频内容

直接下载字幕通常比下载整段视频更快、更稳，也更便于继续处理。  
所以这个技能虽然覆盖视频、音频、封面等下载，但会把“字幕优先”作为默认工作流。

## 仓库结构

```text
bilibili-skill/
├─ README.md
├─ README.en.md
└─ bilibili-download/
   ├─ SKILL.md
   ├─ agents/
   │  └─ openai.yaml
   ├─ references/
   │  └─ bbdown-reference.md
   └─ scripts/
      ├─ bbdown_batch.py
      └─ srt_to_txt.py
```

## 技能能力

`$bilibili-download` 会在这些场景触发：

- 用户提到 Bilibili / B站 / 哔哩哔哩
- 用户给出 B 站视频、合集、系列、收藏夹、UP 空间链接
- 用户提到 `BBDown`
- 用户要下载字幕、视频、音频、封面、弹幕或视频信息
- 用户需要把字幕转成 `txt` 供 AI 使用

## 已整理进技能的经验

这些经验已经写进 skill 和参考文档里：

- `BBDown` 是主工具，不再重复发明下载器
- 对 AI 工作流，更推荐 `字幕 -> txt`
- 老版本 `BBDown` 遇到新版 `space.bilibili.com/<mid>/lists/<sid>?type=...` 链接时，可能要先转成旧版 `medialist/play/...` 链接
- 下载 AI 自动生成字幕时，需要显式加 `--skip-ai false`
- 某些视频本身就是没有字幕，不要无意义重试

## 依赖

至少需要这些条件之一：

- `BBDown` 已加入 `PATH`
- 或者你有 `BBDown.exe` 的本地路径
- 可选：`ffmpeg`
  说明：字幕、封面、信息解析通常不依赖 `ffmpeg`，但合并音视频时经常需要它

## 安装方式

### 方式 1：把技能目录复制到 Codex skills 目录

把仓库里的 `bilibili-download/` 复制到：

- `$CODEX_HOME/skills/`
- 或默认目录 `~/.codex/skills/`

复制后目录结构类似：

```text
~/.codex/skills/bilibili-download/
```

### 方式 2：从这个仓库直接取技能目录

如果你只是想复用这个 skill，不必关心仓库名，真正需要放进 skills 目录的是：

```text
bilibili-download/
```

## 快速使用

### 直接让 AI 用 skill

示例提示词：

```text
Use $bilibili-download to download subtitles from this Bilibili collection and convert them to txt.
```

```text
Use $bilibili-download to download the cover and audio from this Bilibili video.
```

### 直接调用仓库内脚本

下载字幕并转成 `txt`：

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode subtitle --work-dir "<output-dir>" --to-txt
```

下载视频：

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode video --work-dir "<output-dir>"
```

下载音频：

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode audio --work-dir "<output-dir>"
```

下载封面：

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode cover --work-dir "<output-dir>"
```

查看合集/列表信息：

```bash
python bilibili-download/scripts/bbdown_batch.py "<url>" --mode info
```

## 新版合集链接兼容

这个仓库内置了一个很实用的兼容逻辑。

如果用户给的是这种新版链接：

```text
https://space.bilibili.com/<mid>/lists/<sid>?type=season
```

脚本会自动转成：

```text
https://www.bilibili.com/medialist/play/<mid>?business=space_collection&business_id=<sid>
```

如果是：

```text
https://space.bilibili.com/<mid>/lists/<sid>?type=series
```

会自动转成：

```text
https://www.bilibili.com/medialist/play/<mid>?business=space_series&business_id=<sid>
```

## 字幕转 txt

仓库提供了单独的转换脚本：

```bash
python bilibili-download/scripts/srt_to_txt.py "<file-or-dir>"
```

它会：

- 去掉字幕序号
- 去掉时间戳
- 保留字幕正文
- 输出同名 `.txt`

## 参考来源

- 主下载器项目：[`nilaoda/BBDown`](https://github.com/nilaoda/BBDown)

## 说明

这个仓库是对 `BBDown` 使用经验的整理与技能化封装，不替代 `BBDown` 本身。  
如果用户问的是最新 release、最新兼容性、最新参数变化，应该重新在线核对，而不是只依赖仓库内的静态说明。
