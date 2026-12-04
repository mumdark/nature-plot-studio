# Nature Plot Studio

简体中文 · [English](README_EN.md)

面向 Cell、Nature、Science（CNS）及其重点子刊投稿的 Codex 科研绘图技能。可以从数据制作论文图，也可以统一已有图的样式。

- 统一字体、线宽、刻度和图例。
- 保存项目配色，让同一类别在不同图里用同一个颜色。
- 按实际阅读尺寸检查导出图里的字号、重叠和裁切。
- 复用布局结果检查对象对齐、连接关系和独立区域占位。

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
