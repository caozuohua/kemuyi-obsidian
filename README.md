# 科目一驾考知识卡片 · Obsidian 知识图谱

把零散的驾驶理论知识整理成可以关联、检索、自测和持续校对的学习资料。面向正在准备中国大陆汽车类驾驶证科目一考试的学习者，以及希望共同改进知识库的贡献者。

**当前内容版本：0.3.0（候选版）** · 中文 · 本地优先 · 无账号、无模型 API、无专用服务器

> 非官方学习资料，不是官方题库，也不能作为实际驾驶的唯一依据。请以现行法规、交通指挥、适用地区的官方要求及考试说明为准。不承诺通过率或题库覆盖率。

## 先看内容

- [科目一总览](科目一总览.md)：七个主题、64 个双链节点。新增 36 篇各附一道可折叠的原创自测。
- [易错题型与八道原创情景自测](nodes/易错题型.md)：用具体情景理解规则。
- [校车让行文字示意图](nodes/校车与特种车辆.md)：示例图解。
- [考试须知](考试须知.md) · [法规来源与校对](法规来源与校对.md)

### 从三个容易混淆的问题开始

- [车内玻璃起雾，应该开雨刮还是除雾？](nodes/前后窗除雾.md)
- [刚买的二手车从哪天算转让登记期限？](nodes/机动车转让登记.md)
- [罚款逾期未缴，记分会全部清零吗？](nodes/记分周期与清除.md)

共 44 道原创情景自测，其中 8 道集中在易错题型，36 道在新增卡片末尾。在 Obsidian 中点“展开答案与理由”核对思路。其他 Markdown 阅读器可能直接显示答案。

本版以全国通用规则及 C1/C2 初领为主。地区专属题、完整图集与模拟组卷尚未提供。车辆技术内容区分交警提示和具体车型手册，实际操作请查本车说明书。

## 快速开始

**无需 Git：** [下载 ZIP](https://github.com/caozuohua/kemuyi-obsidian/archive/refs/heads/main.zip)，解压；用 [Obsidian](https://obsidian.md/) 的「打开本地仓库」选择解压后的文件夹，打开 `科目一总览.md`。核心内容不依赖第三方插件。图谱视图可展示双链关系，也能直接在 GitHub 浏览上面的 Markdown。

**使用 Git：**

```bash
git clone https://github.com/caozuohua/kemuyi-obsidian.git
```

以后使用 `git pull` 更新。请先保存自己的笔记或使用单独仓库，避免更新冲突。手机网页版尚未上线，计划与本知识库共用同一内容来源。

## 项目结构

| 路径 | 用途 |
| --- | --- |
| `科目一总览.md`、`nodes/` | Obsidian 学习入口与 64 个节点 |
| `考试须知.md`、`法规来源与校对.md` | 考试信息与法规证据 |
| `data/node-index.json` | 稳定节点 ID、主题和校对状态（未来网页索引） |
| `scripts/check_vault.py`、`tests/` | 离线质量检查与回归测试 |
| `docs/` | 内容规范、路线图与版本发布说明 |

## 共同维护

欢迎用 [Issue](https://github.com/caozuohua/kemuyi-obsidian/issues/new/choose) 报告错漏、提供法规证据、建议图解或提交 PR。请先阅读 [贡献指南](CONTRIBUTING.md)、[行为准则](CODE_OF_CONDUCT.md) 与 [内容规范](docs/content-standard.md)。

本地质量检查（Python 3.10+，无需安装依赖）：

```bash
python3 scripts/check_vault.py
python3 -m unittest discover -s tests -v
```

结构检查会递归扫描节点，验证本地链接、Markdown 图片路径、索引、来源标记和表格等。测试另检查部分易错数字和情景答案，但不能确认法律正确性或题库覆盖率；内容仍需人工核对。

## 发展计划与版本

- [路线图](docs/ROADMAP.md) · [更新记录](CHANGELOG.md) · [发布流程](docs/release-process.md)
- [安全与隐私](SECURITY.md) · [授权说明](docs/LICENSING.md)

## 授权

- 原创学习内容：[CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt)，允许署名后的非商业分享和改编，改编作品须按相同或兼容许可共享。
- 原创软件代码：[MIT](LICENSES/MIT.txt)，允许商业使用，按条款保留许可声明。
- 法规、标准及第三方资料不自动纳入授权；公共领域与法定例外不受额外限制。

详见 [仓库许可](LICENSE) 与 [授权范围](docs/LICENSING.md)。
