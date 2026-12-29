# Nature Plot Studio

简体中文 · [English](README_EN.md)

面向 Cell、Nature、Science（CNS）及其重点子刊投稿的 Codex 科研绘图技能。根据每张图的需求选择绘图方式。

- **常规绘图**　从数据出图或统一已有图的样式，检查文字、裁切和图层对齐。
- **[代码复用](references/reuse.md)**　直接运行原代码，保留原有版式和导出尺寸。数据增加时按需调整空间。
- **[参考图复现](references/reproduce.md)**　优先查找原文提供的绘图代码。没有可用代码时，按参考图的设计呈现目标数据。

三种方式共用 `.plotskill/style.json` 中的分组配色。复用和复现保留原有视觉风格，只调整项目配色、用户指定的内容和适配数据所需的细节。

内置 Matplotlib 和 ggplot2 适配器。

## 主题样卡

样卡展示默认字号、线宽和分类色板。主标题 10 pt，轴名和图例标题 9 pt，刻度和图例条目 8 pt。

![主题样卡预览](references/theme-specimen.png)

## 安装与使用

在 WorkBuddy、Codex 等支持技能的工具中，发送下面这条提示词安装。

```text
请安装 https://github.com/mumdark/nature-plot-studio 仓库根目录下的技能。
```

安装后调用

```text
$nature-plot-studio 用当前目录的数据画一张论文配图，导出为 PDF。
```

已安装的技能会在每次绘图任务开始时检查 GitHub `main`，网络不可用时继续使用本地版本。[版本同步说明](references/upstream-sync.md)
