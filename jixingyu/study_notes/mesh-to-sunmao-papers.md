# 网格 / 三维模型 → 榫卯结构：已有论文核查

检索日期：2026-12-23。  
范围：以论文 PDF/HTML、官方项目页、出版社页面为准。博客与百科不作为证据。

分类约定：

- **(a)** 真正的 mesh / 三维模型 → 榫卯转换  
- **(b)** mesh → 互锁平面拼板  
- **(c)** mesh / voxel → LEGO / 砖块  
- **(d)** 榫卯或木作设计，但**不以 mesh 为输入**

---

## 直接答案

**没有找到一篇已经发表、并且以任意三维网格为输入、端到端输出可重复拼搭的「榫卯积木」结构的论文。**

最接近、且已打开原文核对过的工作是：

1. **Yang, Wang, Mitra：Mesh2Fab / Reforming Shapes for Material-aware Fabrication**  
   输入是多部件三角网格，木作输出里会生成榫舌和卯孔。这是家具式木构件加榫卯，不是离散榫卯积木库。检索任务里写的 “Fu et al.” 与原文作者不符。
2. **Wang, Song, Pauly：DESIA**  
   可从体素形体或已分好的板件出发，板件路径会布置 mortise-and-tenon 等木工节点。体素路径输出的是互锁谜题块，不是传统榫卯积木。
3. **Xu, Teixeira, Shafiei：CAADRIA 2024 / eCAADe 2023 / 2025**  
   明确做离散木块 + 榫卯。2023 文是框架综述；CAADRIA 2024 把木块编码成体素，按接触关系匹配榫卯并生成几何；2025 文用形状语法和体素规则生成装配。这三篇都**不以任意 mesh 为输入**。

对寒假课题「把三维物体转成榫卯积木、并对照 BrickGPT / mesh2brick」而言：现成文献能借的是 **mesh→砖块离散化**、**mesh→互锁切片**、**多部件网格上生成榫卯几何**，还没有一篇把这三件事合成「mesh → 榫卯积木」。

---

## 已核对论文总表

| 论文 | 输入 | 输出结构 | 节点类型 | 是否真榫卯 | 类别 | URL |
| --- | --- | --- | --- | --- | --- | --- |
| Yang, Wang, Mitra. *Mesh2Fab*（arXiv 2014）；正式题名 *Reforming Shapes for Material-aware Fabrication*（SGP / CGF 2015） | 多部件三角网格 | 按目标材料重塑后的零件 + 连接说明 | 木–木含 edge-edge / post-rail / post-face / edge-face；并生成榫舌/卯孔 | 是，但是家具木作榫卯，不是积木系统 | (a) 最接近 | [arXiv HTML](https://arxiv.org/html/1411.3632)；[SGP PDF](https://diglib.eg.org/bitstream/handle/10.1111/cgf12696/v34i5pp053-064.pdf) |
| Wang, Song, Pauly. *DESIA*, TOG 2018 | 最终装配外形：体素形体，或已初始化的板件/框架 | 互锁装配零件 | 体素互锁；板件用 mortise-and-tenon、halved、dovetail | 板件路径用了榫卯；体素路径不是榫卯积木 | (a)/(b) 交叉 | [EPFL PDF](https://infoscience.epfl.ch/server/api/core/bitstreams/570a48a5-cf5f-430a-aff3-5e254e4fff49/content) |
| Cignoni, Pietroni, Malomo, Scopigno. *Field-Aligned Mesh Joinery*, TOG / SIGGRAPH Asia 2014 | 三角网格 + 交叉场 | 可激光切割的平面条带 | 扩展 slit（插槽）互锁 | 否 | (b) | [VCG 项目页](http://vcg.isti.cnr.it/publication/2014/CPMS14/)；[PDF](https://vcgdata.isti.cnr.it/Publications/2014/CPMS14/joinery_lowres.pdf) |
| Hildebrand, Bickel, Alexa. *crdbrd*, CGF 2012 | 三维形体抽象（出版社摘要写 3D shapes） | 互相插入的平面切片 | 预制 slit，滑动装配 | 否 | (b) | [DOI](https://doi.org/10.1111/j.1467-8659.2012.03037.x)；[EG 条目](https://diglib.eg.org/handle/10.1111/v31i2pp583-592) |
| Testuz, Schwartzburg, Pauly. *Automatic Generation of Constructable Brick Sculptures*, EG 2013 | 三维 mesh 的体素化 | 可搭建 LEGO 砖与说明书 | LEGO 凸点互锁 | 否 | (c) | [EG PDF](https://diglib.eg.org/server/api/core/bitstreams/3fbdf89b-339e-4f00-b3cf-9604fd1744e2/content) |
| Pun et al. *BrickGPT* / 本地 `mesh2brick` | 文本生成砖结构；数据集与本地工具从 mesh 体素化 | 1 单位高轴对齐砖 | LEGO 式上下咬合 | 否 | (c) | [arXiv HTML](https://arxiv.org/html/2505.05469)；本地 `/home/redarcher/projects/tutorials/BrickGPT/src/mesh2brick/` |
| Fanni et al. *Approximating shapes with standard and custom 3D printed LEGO bricks*, STAG 2021 | 三维模型 | 标准砖 + 定制打印外壳 | LEGO | 否 | (c) | [EG PDF](https://diglib.eg.org/server/api/core/bitstreams/4bbcaec3-c9bc-4cdb-ada7-2eef51883640/content) |
| Wang, Song, Isvoranu, Pauly. *Design and Structural Optimization of Topological Interlocking Assemblies*, TOG 2019 | 自由曲面 | 凸块规则排布 | 无显式榫卯，靠几何互锁 | 否 | (c) 近邻：mesh/曲面 → 砌块 | [EPFL PDF](https://infoscience.epfl.ch/server/api/core/bitstreams/efd63a6a-6d20-4525-8d02-4525134a7731/content) |
| Chen, Wang, Song, Bickel. *Computational Design of High-level Interlocking Puzzles*, TOG 2022 | 体素化形体 | 高难度互锁谜题块 | 体素互锁 | 否 | 近邻 | [EPFL PDF](https://infoscience.epfl.ch/server/api/core/bitstreams/478ecf79-4596-4ec6-8728-21426a526b22/content) |
| Ma et al. *RL-Lock*, arXiv 2026 | 体素网格 | 互锁零件分解 | 体素互锁 | 否 | 近邻 | [arXiv](https://arxiv.org/abs/2608.01744) |
| Xu, Teixeira, Shafiei. *Frameworks in Flexible Timber Design Systems Combining Mortise-Tenon Joints and Discrete Timber Blocks*, eCAADe 2023 | 文献与框架，不是 mesh | 提出离散木块 + 榫卯设计框架 | 榫卯 | 讨论真榫卯，但未实现 mesh 转换 | (d) | [CuminCAD PDF](https://papers.cumincad.org/data/works/att/ecaade2023_142.pdf) |
| Xu, Teixeira, Shafiei. *Exploring Rule-Based Discrete Timber Design With Mortise-Tenon Joints*, CAADRIA 2024 | 离散木块及其体素编码，不是 mesh | 带榫卯几何的离散木装配与装配顺序 | 榫卯 | 是离散榫卯，但不是 mesh 转换 | (d) | [CuminCAD PDF](https://papers.cumincad.org/data/works/att/caadria2024_37.pdf) |
| Jiang, Gao, Zhang, Yuan. *Mortise and Tenon Beam-to-Beam Joints Solver for Discrete Timber Structures*, eCAADe 2024 | 立方杆件集合，不是 mesh | 梁-梁榫卯几何、有限元比较、机器人刀路 | 榫卯 | 是杆件榫卯，但不是 mesh 转换 | (d) | [CuminCAD PDF](https://papers.cumincad.org/data/works/att/ecaade2024_155.pdf) |
| Xu, Teixeira, Shafiei. *Rule-Based Generative Design Principles for Discrete Mortise-Tenon Timber Assemblies*, eCAADe 2025 | 规则、体素离散、形状语法 | 可重构离散榫卯木装配 | 榫卯 | 是离散榫卯，但不是 mesh 转换 | (d) | [CuminCAD PDF](https://papers.cumincad.org/data/works/att/ecaade2025_194.pdf) |
| Noeckel, Zhao, Curless, Schulz. *Fabrication-Aware Reverse Engineering for Carpentry*, SGP 2021 | 多视角照片 | 可加工板件 CAD | 平面贴合；实现里用钉子 | 否；作者写明未恢复榫卯内部结构 | 逆向，不是正向转换 | [arXiv HTML](https://arxiv.org/html/2107.09965) |
| Liu, Dutt, Li, Mitra. *WoodCrafter*, arXiv 2026 | 设计简述 / 草图 / 文本 | 木搁板装配 + 节点与受力检查 | mortise-and-tenon、dado、dowel 等 | 会生成榫卯几何，但输入不是 mesh | (d) | [arXiv HTML](https://arxiv.org/html/2612.09051) |
| 黄雨萌. 《3D打印技术下的新型榫卯结构设计研究》, 2026 | 作者自建榫卯数字模型 | 3D 打印榫卯构件与幕墙实例 | 榫卯 | 是榫卯设计，不是 mesh 自动转换 | (d) | [期刊 PDF](https://cjournal.hep.com.cn/1003-7241/CN/PDF/10.20033/j.1003-7241.(2026)08-0184-05) |

说明：`crdbrd` 的全文 PDF 未能打开，表中输入/输出依据 Eurographics 数字图书馆与 Crossref 出版社摘要，细部算法标为未全文核对。

---

## 高相关论文：输入、流程、输出、原文证据

### 1. Mesh2Fab / Reforming Shapes for Material-aware Fabrication

- **核对文本**：arXiv HTML/PDF，以及 SGP 2015 正式 PDF。  
- **作者更正**：原文作者是 Yong-Liang Yang, Jun Wang, Niloy J. Mitra。不是 Fu et al.  
- **正式发表**：Eurographics Symposium on Geometry Processing 2015, *Computer Graphics Forum* 34(5)。题名由 *Mesh2Fab: Reforming Shapes for Material-specific Fabrication* 改为 *Reforming Shapes for Material-aware Fabrication*。  
- **输入**：多部件模型，每个零件是三角网格。  
- **流程**：按目标材料（木/金属）从数据库替换零件，优化接触角与拓扑，再推断连接类型；对木零件做尺寸修正后用 CSG 切出榫卯。  
- **输出**：重塑后的形体、零件尺寸、连接说明；木作情况下生成榫舌和卯孔。  
- **和课题的距离**：它从 mesh 出发并生成榫卯，但目标是家具/构件可制造化，零件不是一套可重复积木，也没有 BrickGPT 那种离散零件库与结构化积木文本。

原文：

> “The input to our framework is a multi-component model P expressed as a set of parts {P1,P2,...,PN }. Each part is represented by a triangular mesh.”  
> — SGP 2015 PDF，§4.1

> “After the assignment, for neighboring parts connected by edge-edge, post-rail, post-face, edge-face joints, we further verify whether the part is a tenon or mortise part (tenon tongue or mortise hole will be generated accordingly, see Fig. 14)”  
> — SGP 2015 PDF，§4.5

> “Forming joints … This is based on several simple CSG operations. First, we use mortise part to subtract tenon part and detect the contact face on the tenon part. Second, we construct the tenon geometry by scaling the contact face and extending to the mortise part. Different scaling factors are applied to generate different physical linkages, such as blind tenon for post-rail, half-blind tenon for edge-edge, through tenon for edge-face.”  
> — SGP 2015 PDF，§4.5

arXiv 预印本有对应表述：

> “we form joint shapes by sculpting corresponding wooden parts to ensure the assembly after fabrication. This is based on several simple CSG operations.”  
> — [arXiv:1411.3632](https://arxiv.org/html/1411.3632)

### 2. Field-Aligned Mesh Joinery

- **核对文本**：VCG 官方项目页 + 官方 PDF。  
- **输入**：三角网格，以及定义在表面上的交叉场。  
- **流程**：沿交叉场采样平面折线 → 生成条带状切片 → 设计切片间 slit 互锁与装配顺序 → 激光切割。  
- **输出**：示意性形体近似，材料示例为纸板。  
- **类别**：(b)。节点是插槽，不是榫卯。

原文：

> “As input, we get a triangle mesh with a cross field defined on its surface”  
> — 官方 PDF，§3

> “We represent an input geometry as a set of planar pieces arranged to compose a rigid structure, by exploiting an efficient slit mechanism.”  
> — [VCG 项目页](http://vcg.isti.cnr.it/publication/2014/CPMS14/)

项目页写明：*ACM Trans. on Graphics - Presented at Siggraph Asia 2014*。所下载 PDF 页脚仍残留旧模板的 2009 年信息，引用时以项目页和 DOI [10.1145/2537852](https://doi.org/10.1145/2537852) 为准。

### 3. crdbrd: Shape Fabrication by Sliding Planar Slices

- **核对程度**：全文 PDF 未打开。已核对 DOI 页元数据、Crossref 摘要、Eurographics 数字图书馆摘要。  
- **出版社摘要中的输入/输出**：用互相交叉的平面切片做三维形体抽象；切片在交线处预制 slit，靠滑动装配；输出可打印或送激光切割的加工计划。  
- **类别**：(b)。Field-Aligned Mesh Joinery 把 crdbrd 当作正交平面切片的先行工作。  
- **是否榫卯**：否。

出版社摘要：

> “We introduce an algorithm and representation for fabricating 3D shape abstractions using mutually intersecting planar cut-outs. The planes have prefabricated slits at their intersections and are assembled by sliding them together. … As an output, we obtain a fabrication plan that can be printed or sent to a laser cutter. We demonstrate the complete process by designing and fabricating cardboard models of various well-known 3D shapes.”  
> — [Eurographics Digital Library 条目](https://diglib.eg.org/handle/10.1111/v31i2pp583-592)；DOI [10.1111/j.1467-8659.2012.03037.x](https://doi.org/10.1111/j.1467-8659.2012.03037.x)

### 4. DESIA: A General Framework for Designing Interlocking Assemblies

- **核对文本**：EPFL 开放 PDF。  
- **输入**：论文写明 “As input we expect the final shape of the assembly”。体素路径直接分解体素形体；板件路径假定零件几何和连接已经给定。  
- **流程**：用 Directional Blocking Graph 判断互锁，再迭代拆出零件或布置节点。  
- **输出**：互锁装配。图 1 包括 voxelized puzzle、plate structure、furniture、frame structure。  
- **榫卯**：板件路径明确使用 mortise-and-tenon。体素路径是积木式互锁块，但节点不是榫卯。

原文：

> “As input we expect the final shape of the assembly, from which the component parts are either constructed from scratch … or explicitly initialized”  
> — DESIA PDF，§4

> “we consider mortise-and-tenon, halved, and dovetail joints that restrict each part to move along a single direction”  
> — DESIA PDF，§5.2

> “Given a voxelized shape and a desired number of parts N as input, our goal here is to decompose the voxel set into a collection of parts that form an interlocking assembly”  
> — DESIA PDF，§5.1

### 5. Xu 等 eCAADe 2023：离散木块 + 榫卯

- **核对文本**：CuminCAD PDF `ecaade2023_142.pdf`。  
- **是否从三维模型出发**：否。这是框架论文：回顾榫卯、离散策略和形状语法，提出后续研究框架。结论写明这是 ongoing research 的初步结果。  
- **类别**：(d)。

原文：

> “this paper develops a new framework that combines MTJs and discrete timber blocks to generate architectural forms through rule-based shape grammars.”  
> — eCAADe 2023 PDF，Abstract

> “This paper outlines the preliminary outcome and framework for ongoing research”  
> — eCAADe 2023 PDF，Conclusions

### 6. Xu 等 CAADRIA 2024：离散木块接触关系 → 榫卯几何

- **核对文本**：CuminCAD PDF `caadria2024_37.pdf`。  
- **输入**：离散木块及其体素编码；不是任意三角网格。  
- **流程**：归纳榫卯类型并编码 → 给木块生成体素 → 按体素接触和向量关系匹配榫卯类型 → 用相交体积和切割平面得到负体积 → 从木块上减掉。  
- **输出**：带榫卯的离散木装配，以及装配顺序和插入方向。  
- **类别**：(d)。后半段“块已接触后再挖榫卯”与课题最接近。

原文：

> “The third phase integrates the data on various MTJ types and block combinations to automatically generate available MTJ geometries.”  
> — CAADRIA 2024 PDF，§3

> “As shown in Figure 4c, the sequencing of voxel generation within each block begins at the centre and incrementally extends towards the edges.”  
> — CAADRIA 2024 PDF，§3.2

> “It begins with searching for available MTJ types of intersecting blocks and then proceeds to generate geometries based on the matched MTJs.”  
> — CAADRIA 2024 PDF，§3.3

### 6b. Jiang 等 eCAADe 2024：立方杆件接触区 → 梁-梁榫卯

- **核对文本**：CuminCAD PDF `ecaade2024_155.pdf`。  
- **输入**：Rhino 中尚未开榫卯的立方杆件集合；杆件须为封闭实体，相邻杆件之间有接触区。  
- **流程**：用 R-Tree 重组数据，布尔运算找出接触区，再按接触区比例生成榫卯；随后做有限元比较和机器人刀路。  
- **输出**：梁-梁榫卯几何与加工路径。论文用 603 根胶合木构件的木亭验证。  
- **类别**：(d)。同样假定杆件和接触关系已经给定。

原文：

> “the 3D model is a collection of cubic bars”  
> — eCAADe 2024 PDF，Parametric timber joints modelling

> “there are contact zones at the cross-interlocking nodes between bars, and the contact zones are defined as two phases.”  
> — eCAADe 2024 PDF，Parametric timber joints modelling

### 6c. Xu 等 eCAADe 2025：离散榫卯木装配的规则生成

- **核对文本**：CuminCAD PDF `ecaade2025_194.pdf`。  
- **输入**：规则集、体素离散空间、形状语法；实现写在 Grasshopper。  
- **输出**：分层、整合、曲面三类离散榫卯木装配，并用机器人铣削验证节点。  
- **是否 mesh 转换**：正文没有把任意三角网格当作输入。它从规则和体素格子生成装配。  
- **类别**：(d)，但是课题在“离散榫卯块 + 规则生成”上最接近的建筑文献。

原文：

> “By employing voxel-based discretization and parametric shape grammars, principles of traditional timber framing and MTJs are reinterpreted”  
> — eCAADe 2025 PDF，Abstract

> “The computational system is built in Grasshopper using custom Python components for rule application, block manipulation, and assembly aggregation within a voxel discretization framework.”  
> — eCAADe 2025 PDF，Methods

### 7. Fabrication-Aware Reverse Engineering for Carpentry

- **核对文本**：arXiv HTML。  
- **输入**：木作实物的多视角照片，不是 mesh。中间会得到点云，但目标是从图像恢复可加工板件。  
- **输出**：板件 CAD 与连接界面。实现里每个接触用两颗钉子。  
- **榫卯**：作者明确说当前假设平面接触，因为榫卯内部结构不拆开往往看不见。  
- **类别**：从三维观测恢复木作，方向与“mesh → 榫卯”相反。

原文：

> “The input to our algorithm is a set of images of a carpentered object taken from different viewpoints.”  
> — arXiv HTML，§3

> “In our implementation we use two nails for each contact between parts”  
> — arXiv HTML，§6

> “We currently assume planar contacts, both because they are common and because the internal structure of joints cannot always be observed without disassembly (such as with mortise and tenon joints).”  
> — arXiv HTML，§6

### 8. BrickGPT 与本地 mesh2brick（课题对照，不是本题主答案）

- **核对文本**：BrickGPT arXiv HTML；本地 `mesh2brick` 代码与 README。  
- **BrickGPT 主任务**：文本 → 稳定砖结构。数据集构建阶段会把 ShapeNet mesh 体素化再铺砖。  
- **本地 mesh2brick**：README 写明把 mesh 转成砖结构；代码先 `mesh2voxel`，再 `voxel2brick`。砖是 1 单位高矩形。  
- **类别**：(c)。连接是乐高式咬合，不是榫卯。

原文 / 本地证据：

> “Given a 3D mesh, we voxelize and downsample it into a 20×20×20 grid world”  
> — BrickGPT HTML，Shape-to-Brick

> `mesh2brick` is a utility package for converting an input mesh file into a brick structure  
> — `/home/redarcher/projects/tutorials/BrickGPT/src/mesh2brick/README.md`

> `Represents a 1-unit-tall rectangular brick.`  
> — `/home/redarcher/projects/tutorials/BrickGPT/src/mesh2brick/src/mesh2brick/data/brick_structure.py`

### 9. Automatic Generation of Constructable Brick Sculptures

- **核对文本**：Eurographics 2013 short paper PDF。  
- **输入**：3D mesh 体素化。  
- **输出**：可搭建 LEGO 模型与说明书。  
- **类别**：(c)。

原文：

> “We propose a system that, starting with a voxelization of a 3D mesh, merges voxels to form larger bricks”  
> — EG 2013 PDF，Abstract

> “We transform a mesh representation of an object into a discrete set of voxels”  
> — EG 2013 PDF，§2

### 10. Legolization: Optimizing LEGO Designs

- **核对文本**：作者公开 PDF `https://www.cs.columbia.edu/~yonghao/siga15/luo-Legolization.pdf`。  
- **输入**：带颜色的多边形三维模型；算法假定已有体素表示。  
- **流程**：体素化后寻找 maximal voxel-filling layout，用力平衡分析找出弱区，再在弱区附近反复改布局。  
- **输出**：兼顾颜色、砖数和稳定性的 LEGO 布局。  
- **类别**：(c)。连接是乐高咬合，不是榫卯。

原文：

> “The input of our method is a polygonal 3D model with colors. We assume that its voxelized representation is given”  
> — Legolization PDF，Problem definition

> “Building atop our stability analysis, we present a layout refinement algorithm that iteratively improves the structure around the weak portion, allowing for automatic generation of a LEGO brick layout from a given 3D model”  
> — Legolization PDF，Abstract

---

## 本课题最能借用的论文

按“从三维形体走到可装配离散结构”排序：

1. **本地 mesh2brick + BrickGPT Shape-to-Brick + Testuz et al. 2013**  
   提供 mesh → voxel → 离散砖布局的现成路径。课题要把砖换成榫卯块，需要另做零件库、接口和连接图。
2. **Yang et al. Mesh2Fab / SGP 2015**  
   提供“在已有零件接触处生成榫舌/卯孔”的几何步骤。它假设输入已经是多部件网格，并且会按材料重塑零件。
3. **DESIA 2018**  
   提供互锁装配的图模型；板件路径直接使用 mortise-and-tenon。若课题先把形体离散成块，再决定哪一块当榫、哪一块当卯，可借鉴它的单方向可动约束。
4. **Field-Aligned Mesh Joinery 与 crdbrd**  
   提供 mesh → 可加工互锁切片。适合平面拼板，不适合作为榫卯积木的最终表示。
5. **Xu et al. CAADRIA 2024 / eCAADe 2025；Jiang et al. eCAADe 2024**  
   提供离散木块或立方杆件在接触处生成榫卯的步骤。它们不解决“任意 mesh 自动变成积木”。
6. **WoodCrafter 2026**  
   提供榫卯/圆棒等节点的几何检查与受力检查。输入是设计简述，不是 mesh。

可借用的组合方式：先用 mesh2brick / Legolization 一类方法把形体离散到格子，再按 Xu CAADRIA 2024 / Jiang 2024 / DESIA 的接口规则给相邻块分配榫卯，最后用 Mesh2Fab 或 WoodCrafter 的方式生成并检查榫舌与卯孔几何。这一组合是根据已核对论文能力做出的课题建议，文献中尚未出现现成系统。

---

## 看起来相关、但并不是 mesh → 榫卯

| 论文 | 原因 |
| --- | --- |
| Xu et al. eCAADe 2023 | 真榫卯 + 离散木块，但是框架论文，不以 mesh 为输入。 |
| Xu et al. CAADRIA 2024 | 真离散榫卯生成，输入是离散木块和体素编码。 |
| Jiang et al. eCAADe 2024 | 真梁-梁榫卯生成，输入是立方杆件集合。 |
| Xu et al. eCAADe 2025 | 真离散榫卯生成，输入是规则和体素格子。 |
| WoodCrafter 2026 | 会造 mortise-and-tenon，输入是 brief / sketch / text。 |
| 黄雨萌 2026 | 3D 打印榫卯设计，输入是作者建模的榫卯构件。文中提到切片软件可在拆件时生成榫卯连接，这是软件功能描述，不是 mesh-to-榫卯论文。 |
| Noeckel et al. 2021 | 从照片恢复木作；连接用钉子；明确未恢复榫卯内部。 |
| Field-Aligned Mesh Joinery；crdbrd；Schwartzburg & Pauly 2013 | mesh/形体 → 平面互锁切片。 |
| Testuz 2013；Fanni 2021；BrickGPT / mesh2brick；Legolization | mesh/模型 → LEGO 砖。 |
| TIA 2019 | 自由曲面 → 拓扑互锁凸块，无榫卯。 |
| High-level Interlocking Puzzles 2022；RL-Lock 2026 | 体素形体 → 互锁谜题块。 |
| 大量中文力学/抗震论文 | 研究既有榫卯节点性能，不做三维模型转换。OpenAlex 检索“榫卯 三维模型 生成”返回的前列结果属于这类或施工/教学文章。 |

Lau, Ohgawara, Mitani, Igarashi, *Converting 3D furniture models to fabricatable parts and connectors*, SIGGRAPH / TOG 2011：Crossref 摘要写明输入是家具 3D 模型，输出是零件和钉子/螺丝。全文 PDF 未打开，因此只把它列为“相关但节点不是榫卯”的待全文核对项。

Fu et al., *Computational Interlocking Furniture Assembly*, SIGGRAPH 2015：DESIA 引用该文处理已分割板件家具的互锁节点。本次未能打开全文，不断言其节点细节。

Zhou, Chen, Xu, *Automatic Generation of Vivid LEGO Architectural Sculptures*, CGF 2019：EG 摘要表明任务是用砖再现 3D model，全文受限未打开。

---

## 未核对或只核对到摘要的项目

1. **crdbrd 全文**：Wiley 与 EG 全文受限。输入输出依据出版社摘要。  
2. **Lau et al. 2011 全文**：ACM PDF 未能打开。摘要来自 Crossref。  
3. **Fu et al. 2015 Computational Interlocking Furniture Assembly 全文**：未打开。  
4. **Zhou et al. CGF 2019 LEGO architectural sculptures 全文**：EG 访问状态为 restricted。  
5. **Schwartzburg & Pauly, Fabrication-aware Design with Intersecting Planar Pieces, CGF 2013 全文**：本次未下载到 PDF。EG 摘要表明它生成互锁平面片。  
6. **CNKI / 万方未开放全文的中文论文**：本次用 OpenAlex 与期刊开放 PDF 检索，没有找到“网格转榫卯积木”的已打开中文论文。不能据此断言中文库中绝对没有，只能说本次主源检索未核实到。  
7. **检索任务中的 “Mesh2Fab Fu et al.”**：已打开原文，作者不是 Fu。  
8. **Field-Aligned Mesh Joinery PDF 页脚年份**：PDF 残留 2009 模板信息；会议与期刊信息以 VCG 项目页和 DOI 为准。

---

## 来源列表

### 已打开的论文或官方页

- Yang, Wang, Mitra. Mesh2Fab. arXiv:1411.3632. https://arxiv.org/abs/1411.3632 ；HTML https://arxiv.org/html/1411.3632 ；PDF https://arxiv.org/pdf/1411.3632  
- Yang, Wang, Mitra. Reforming Shapes for Material-aware Fabrication. SGP 2015 / CGF. PDF https://diglib.eg.org/bitstream/handle/10.1111/cgf12696/v34i5pp053-064.pdf ；DOI https://doi.org/10.1111/cgf.12696  
- Cignoni, Pietroni, Malomo, Scopigno. Field-Aligned Mesh Joinery. 项目页 http://vcg.isti.cnr.it/publication/2014/CPMS14/ ；PDF https://vcgdata.isti.cnr.it/Publications/2014/CPMS14/joinery_lowres.pdf ；DOI https://doi.org/10.1145/2537852  
- Wang, Song, Pauly. DESIA. TOG 2018. PDF https://infoscience.epfl.ch/server/api/core/bitstreams/570a48a5-cf5f-430a-aff3-5e254e4fff49/content ；DOI https://doi.org/10.1145/3272127.3275034  
- Wang, Song, Isvoranu, Pauly. Design and Structural Optimization of Topological Interlocking Assemblies. TOG 2019. PDF https://infoscience.epfl.ch/server/api/core/bitstreams/efd63a6a-6d20-4525-8d02-4525134a7731/content ；DOI https://doi.org/10.1145/3355089.3356489  
- Chen, Wang, Song, Bickel. Computational Design of High-level Interlocking Puzzles. TOG 2022. PDF https://infoscience.epfl.ch/server/api/core/bitstreams/478ecf79-4596-4ec6-8728-21426a526b22/content ；DOI https://doi.org/10.1145/3528223.3530071  
- Testuz, Schwartzburg, Pauly. Automatic Generation of Constructable Brick Sculptures. EG 2013. PDF https://diglib.eg.org/server/api/core/bitstreams/3fbdf89b-339e-4f00-b3cf-9604fd1744e2/content  
- Fanni, Dal Bello, Sbardellini, Giachetti. Approximating shapes with standard and custom 3D printed LEGO bricks. STAG 2021. PDF https://diglib.eg.org/server/api/core/bitstreams/4bbcaec3-c9bc-4cdb-ada7-2eef51883640/content  
- Pun, Deng, Liu, Ramanan, Liu, Zhu. Generating Physically Stable and Buildable Brick Structures from Text. arXiv:2505.05469. https://arxiv.org/html/2505.05469  
- Xu, Teixeira, Shafiei. Frameworks in Flexible Timber Design Systems Combining Mortise-Tenon Joints and Discrete Timber Blocks. eCAADe 2023. PDF https://papers.cumincad.org/data/works/att/ecaade2023_142.pdf ；DOI https://doi.org/10.52842/conf.ecaade.2023.1.283  
- Xu, Teixeira, Shafiei. Exploring Rule-Based Discrete Timber Design With Mortise-Tenon Joints. CAADRIA 2024. PDF https://papers.cumincad.org/data/works/att/caadria2024_37.pdf  
- Jiang, Gao, Zhang, Yuan. Mortise and Tenon Beam-to-Beam Joints Solver for Discrete Timber Structures. eCAADe 2024. PDF https://papers.cumincad.org/data/works/att/ecaade2024_155.pdf  
- Xu, Teixeira, Shafiei. Rule-Based Generative Design Principles for Discrete Mortise-Tenon Timber Assemblies. eCAADe 2025. PDF https://papers.cumincad.org/data/works/att/ecaade2025_194.pdf ；DOI https://doi.org/10.52842/conf.ecaade.2025.2.195  
- Luo et al. Legolization. TOG 2015. PDF https://www.cs.columbia.edu/~yonghao/siga15/luo-Legolization.pdf ；DOI https://doi.org/10.1145/2816795.2818091  
- Noeckel, Zhao, Curless, Schulz. Fabrication-Aware Reverse Engineering for Carpentry. SGP 2021. https://arxiv.org/html/2107.09965 ；DOI https://doi.org/10.1111/cgf.14375  
- Liu, Dutt, Li, Mitra. WoodCrafter. arXiv:2612.09051. https://arxiv.org/html/2612.09051  
- Ma, Kim, Zhang, Chen, Wang, Song. RL-Lock. arXiv:2608.01744. https://arxiv.org/abs/2608.01744  
- 黄雨萌. 3D打印技术下的新型榫卯结构设计研究. 自动化技术与应用, 2026, 45(8): 184–188. PDF https://cjournal.hep.com.cn/1003-7241/CN/PDF/10.20033/j.1003-7241.(2026)08-0184-05  

### 出版社摘要 / 题录（全文未打开）

- Hildebrand, Bickel, Alexa. crdbrd. CGF 2012. DOI https://doi.org/10.1111/j.1467-8659.2012.03037.x ；EG https://diglib.eg.org/handle/10.1111/v31i2pp583-592 ；Crossref 记录  
- Lau et al. Converting 3D furniture models to fabricatable parts and connectors. TOG 2011. DOI https://doi.org/10.1145/2010324.1964980 ；Crossref 摘要  
- Zhou, Chen, Xu. Automatic Generation of Vivid LEGO Architectural Sculptures. CGF 2019. DOI https://doi.org/10.1111/cgf.13603  

### 本地对照

- `/home/redarcher/projects/tutorials/BrickGPT/src/mesh2brick/README.md`  
- `/home/redarcher/projects/tutorials/BrickGPT/src/mesh2brick/src/mesh2brick/mesh2brick.py`  
- `/home/redarcher/projects/tutorials/BrickGPT/src/mesh2brick/src/mesh2brick/data/brick_structure.py`  
