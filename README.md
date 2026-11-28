# nature-plot-studio v2.0.6

简体中文（默认） · [English](README_EN.md)

> 用于论文和报告的 Codex 科研绘图技能。以 cnsplots 的视觉主题为基础，统一字体、线宽、刻度、图例和项目配色。

你提供数据、希望读者看到的比较，以及成图尺寸和格式。Codex 根据任务决定数据处理、图型和布局，技能提供可复用的视觉规范，并指导 Codex 从最终导出的文件检查可读性。

## 安装

在 Codex 里发送这条指令。技能位于仓库根目录。

```text
$skill-installer 请从 https://github.com/mumdark/nature-plot-studio 安装根目录的技能，安装名为 nature-plot-studio。
```

也可以进入 Codex 的用户技能目录（默认 `~/.codex/skills/`），然后克隆仓库。

```sh
git clone https://github.com/mumdark/nature-plot-studio.git
```

## Codex 调用示例

```text
$nature-plot-studio 用当前目录的数据做一张论文配图，让读者能比较各组的变化幅度。图宽 180 mm，输出到 output，只要 PDF。

$nature-plot-studio 统一这组已有图的视觉风格。同一变量沿用项目配色，对照组使用 #666666，保留原有数据和比较关系。
```

## 工作方式

| 环节 | 技能提供的规则 |
| --- | --- |
| 确定阅读尺寸 | 按用户指定或实际版面宽度构图。正文通栏宽度未知时，可从约 180 mm 开始。为必要标签和图例留出空间，重排时保留用户要求的比较和编码。 |
| 应用视觉主题 | 用清晰的无衬线字体、细轴线和简洁刻度建立层级。将图例靠近它解释的标记，给主要数据足够的对比度。 |
| 保持跨图一致 | 在项目根目录的 `.plotskill/style.json` 记录样式、类别颜色和需要共享的连续色标。同一变量跨图按类别名称取色。 |
| 复核最终成图 | 打开导出的文件，按目标阅读宽度查看标签、图例、遮挡和裁切，对照源数据核验图中范围与视觉编码。PDF 检查脚本可报告页面尺寸、字体和缩放后的有效字号。 |

### 配色如何确定

显式指定的颜色按用户要求的范围生效。新分类变量最多 10 类时按顺序使用 Nature 色板，超过 10 类时使用 RColorBrewer Paired 的 10 个锚点进行 RGB 插值。后续增加类别或绘制子集时，已登记的颜色会保留。对于需要比较的连续色标，可共享单位、范围、坐标变换和颜色节点。[项目样式与配色](references/project-style.md)

## 绘图后端与工具

- Python 适配器使用 Matplotlib，连续色标使用 NumPy。
- R 适配器使用 ggplot2 3.4 或更新版本。读项目样式的示例使用 jsonlite，安装 systemfonts 可自动匹配本机字体。
- 其他绘图后端可读取同一份项目样式，使用后端自己的接口应用字体、线宽和色标。
- 可选的 PDF 字号检查使用 PyMuPDF。文字图层的读数可辅助检查，位置、遮挡和栅格化内容仍通过渲染成图来判断。

[技能说明](SKILL.md) · [主题样卡](references/theme-specimen.pdf) · [后端适配指南](references/visual-theme.md) · [成图检查](references/figure-review.md)

## 主题来源

本技能的视觉起点来自 Farid Rashidi 的 cnsplots 0.5.0。[上游项目](https://github.com/faridrashidi/cnsplots) · [第三方声明](THIRD_PARTY_NOTICES.md)
