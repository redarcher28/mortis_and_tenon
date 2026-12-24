# 榫卯积木：零件库怎么定，以及如何替代 m×n 表示

## 问题

寒假课题三要求做「AI 辅助榫卯积木结构设计」。相对 BrickGPT 的乐高砖，榫卯更灵活，因此出现两个紧挨着的问题：

1. 定哪些类型的榫卯块，才足够通用？
2. 榫卯块本身已经不能再用 `m×n` 表达，应该换成什么表示？

## 短答案

课题文档**没有**给出官方零件库，也不存在一套被学界或产品界共同承认的「万能榫卯块」。  
对这个课题来说，「足够通用」指的是：**有限的零件族 + 有限的接口类型**，能拼出课题举例的椅子、飞机、中式小亭，并且每块零件都能被规则检查。

不要去枚举传统家具里的全部榫卯名称。传统分类本身就不统一，而且面向的是家具和古建，不是可重复拼搭的积木系统。

`m×n` 必须换成：

**零件类型 + 三维尺寸 + 三维位姿 + 接口（ports）+ 显式连接关系。**

这与课题要求的结构化文本一致：零件、位置、方向和连接关系。

---

## 1. 课题实际规定了什么

来源：`/mnt/d/Documents/xwechat_files/wxid_iokw5yglkovc22_76a4/msg/file/2026-12/27年寒假线下课题介绍.docx`，课题三。

文档原文要点：

- 「榫卯积木是一种通过节点和连接关系搭建结构的模块化设计对象。」
- 「与普通积木主要依靠上下堆叠不同，榫卯积木需要考虑零件的位置、方向以及不同面之间的连接关系。」
- 「需要根据榫卯积木自身的组件和连接方式重新表达结构。」
- 小组需要「用结构化文本描述零件、位置、方向和连接关系」。
- 示例需求：「生成一架小飞机」「生成一把椅子」「生成一个中式小亭子」。
- 评估关注：零件格式、位置和连接关系是否完整；是否存在重叠、错误连接或不连通的部分。

文档**没有**规定：

- 零件清单、尺寸网格、榫卯种类编号；
- 必须复刻某一套商业积木；
- 必须覆盖传统家具的全部榫卯。

课题配图 `image4.png` 展示的是开槽互锁的木块装配体：有横梁、立柱、端部凸榫和侧面槽口。图中**没有**零件编号或尺寸表。因此只能把它当作「接口在多个面上、零件可立可卧」的视觉证据，不能从图中反推出完整零件库。

---

## 2. 为什么不能沿用 BrickGPT 的 m×n

### 2.1 论文自己的定义

BrickGPT 论文写明，每块砖的状态是：

> \( b_i = [h_i, w_i, x_i, y_i, z_i] \)  
> \( h_i \) 和 \( w_i \) 分别是 X、Y 方向长度。

同一节还写：

> All bricks are 1-unit-tall, axis-aligned cuboids, and the order of \( h \) and \( w \) encodes the brick’s orientation about the vertical axis.

文本格式是 `h×w (x,y,z)`。允许尺寸只有 `1×1, 1×2, 1×4, 1×6, 1×8, 2×2, 2×4, 2×6` 及其对调。

来源：[BrickGPT 论文 HTML](https://arxiv.org/html/2505.05469)，Brick Representation 与 Instruction Fine-tuning Dataset 两节。

### 2.2 代码里的同一假设

`Brick` 被注释为 `Represents a 1-unit-tall rectangular brick.`，字段只有 `h, w, x, y, z`。  
朝向由 `ori = 1 if self.h > self.w else 0` 推出，只有绕竖直轴的两种平面朝向。  
占用范围是 `slice(self.x, self.x + self.h), slice(self.y, self.y + self.w), self.z`，一块砖只占一层。

来源：

- `/home/redarcher/projects/tutorials/BrickGPT/src/brickgpt/data/brick_structure.py` 第 15–48 行
- `/home/redarcher/projects/tutorials/BrickGPT/src/brickgpt/data/brick_library.json`
- `/home/redarcher/projects/tutorials/BrickGPT/src/brickgpt/models/brickgpt.py` 第 380–385 行

`m×n` 能成立，是因为乐高砖默认：高度恒为 1、只在水平面旋转、连接几乎只发生在上下表面。榫卯积木这三条都不成立：零件有三维外形，可以立放，接口分布在不同面上。

---

## 3. 传统榫卯分类为什么不能直接当积木零件库

### 3.1 学界没有统一分类

Shang 等人 2024 年在 *BioResources* 的论文写明：

> To date, no universally recognized classification method or indexing system for MT forms has been established.

该文给出 6 级形态分类，推出 352 种可能节点类型、1056 种理论组合，并筛出 198 种典型形态。分类从构件本身开始：按林业标准 LY/T 1788-2023，宽厚比 \( R < 2 \) 为方材（scantlings），\( R \ge 2 \) 为板材（boards）；再区分方材-方材、板材-板材、方材-板材，以及端面、侧面、表面等结合部位。

来源：[Shang et al., BioResources 19(3), 2024](https://bioresources.cnr.ncsu.edu/resources/a-systematic-classification-and-typological-assessment-method-for-mortise-and-tenon-joints/)

这说明两件事：

1. 传统榫卯的「类型」数量远大于一个寒假课题能实现的零件库。
2. 更稳定的起点是**构件类别 + 结合部位**，而不是先背榫卯名称表。

### 3.2 博物馆条目描述的是家具节点，不是积木模块

故宫博物院对「夹头榫」的说明是：

> 案形结体家具的基本制法之一。腿上端出榫并开口，中夹牙条、牙头，出榫与案底面的榫眼接合。

对「走马销」的说明是：

> 在两顺材之间用燕尾状栽销连接，使二者既紧密结合，又可拆卸自如。

来源：

- [故宫博物院：黄花梨木翘头案](https://www.dpm.org.cn/collection/gear/231887.html)
- [故宫博物院：走马销](https://www.dpm.org.cn/lemmas/240927.html)

这些条目证明传统榫卯种类很多、且与家具功能绑定。它们**没有**给出一套通用积木零件表。

---

## 4. 现有积木和计算系统实际怎么定零件

下面只记录一手产品页或论文自己写出的规格。商业套装之间互不兼容，不能把某一家的清单直接当成课题标准。

### 4.1 古建向榫卯积木：有限形状 + 槽口连接

Sing2sky 的 226 件建筑榫卯套装写明：

- 11 种构件形状；
- 连接方式是槽口互锁；
- 主体厚度 2.5 cm；
- 零件包括多槽立柱、直槽梁、十字槽连接件、大小飞檐、方形连接板、不同长度的阶梯梁等。

来源：[Sing2sky Architecture Mortise & Tenon Building Set](https://sing2sky.com/product/architecture-mortise-tenon-building-set/)

这套库对「中式小亭」很合适，但对「飞机」「椅子」并不天然通用，因为飞檐、阶梯梁是建筑专用件。

晚峰西湖集贤亭原木版产品页只公布零件数 165、完成尺寸等，**没有**公开逐件零件表。新华社/瞭望转载稿提到该迷你亭用了 161 块零件、10 余种榫卯结构。这是建筑复原套装，不是开放拼搭的通用块。

来源：

- [晚峰西湖集贤亭产品页](https://www.wut6muk6woodliving.com/product-page/%E6%99%9A%E5%B3%B0%E8%A5%BF%E6%B9%96%E9%9B%86%E8%B3%A2%E4%BA%AD%E6%A6%AB%E5%8D%AF%E7%A9%8D%E6%9C%A8%E5%8E%9F%E6%9C%A8%E7%89%88)
- [浙江省经济信息中心转载瞭望稿](https://zjic.zj.gov.cn/zkfw/xcfwybz/202503/t20250331_23353093.shtml)（二手转载，零件数细节以此页为准，原始刊物未直接核到）

### 4.2 教学向榫卯积木：把传统榫卯简化成少量接口

A' Design Award 页面记载，上海工艺美术学院的 Concave-Convex 榫卯积木共 211 块，把传统榫卯简化为 30 种，例如方形燕尾榫、T 形榫。高阶玩法目标包括椅子和微缩建筑场景。

来源：[A' Design Award: Concave-Convex](https://competition.adesignaward.com/ada-winner-design.php?ID=150812)

该页没有给出 30 种接口的完整几何定义。能确认的原则是：**通用积木系统会主动简化传统榫卯，而不是复刻全部家具节点。**

### 4.3 开槽积木：用单位尺寸 + 槽口数量命名零件

Everwood Friends 的 Notch Blocks 以 1-3/8 英寸为基本单位。单槽块标注 `Unit geometry: 2 x 1 x 1/2`，双槽块标注 `6 x 1 x 1/2`。入门套装是 48 块、11 种形状。零件名直接描述功能：Single-Notch、Double-Notch、Roof Slant 等。

来源：

- [Original Notch Blocks Step 1](https://everwoodfriends.com/products/original-notch-blocks-step-1-base-set-beginner-set)
- [Single-Notch Block](https://everwoodfriends.com/products/single-notch-block)
- [Double-Notch Block](https://everwoodfriends.com/products/double-notch-block)
- [Notch Blocks 系列页](https://everwoodfriends.com/collections/notch-blocks)

Guidecraft Notch Blocks 89 件套也写明：槽口互相锁定，零件有长短直件、屋顶、隧道等不同形状。

来源：[Guidecraft Notch Blocks Set 89 Pc](https://guidecraft.com/en-int/products/guidecraft-notch-blocks-set-89-pc)

注意：Everwood / Guidecraft 的官方名称是 Notch Blocks，产品页没有自称中国传统榫卯。它们能作为「开槽互锁积木如何建库」的证据，不能直接等同于课题里的榫卯积木。课题配图在外形上更接近这类开槽木块，但课题文档没有指明品牌，这一点标为未核实。

### 4.4 更灵活但仍有限的模块系统：杆件 + 连接件

K'NEX 官网把自己定义为 interlocking rods and connectors。用户组资料进一步列出经典杆长和 8 类连接件。无论具体数字是否以官网零件表为准，模式是清楚的：**通用性来自少量标准接口，而不是来自无限多种异形件。**

来源：

- [K'NEX 官网](https://knexco.com/)
- [K'NEX User Group: Rods and Connectors](https://www.knexusergroup.org.uk/en/knex-hint-A1.html)（用户组页面，不是厂商规格书；杆长细节若要写进实现，应再核官方零件表）

### 4.5 计算论文里的表示：实体零件 + 类型化节点

**Tsugite (UIST 2020)** 把木节点设计空间定义成三维体素网格，输入包括滑动轴、交角、相交木料数量，以及木料截面的高和宽。论文明确说整体结构来自更上层设计，不在该系统范围内。它研究的是「节点几何怎么设计」，不是「积木零件库怎么定」。

来源：

- [Tsugite 项目页](https://www.ma-la.com/tsugite.html)
- [Tsugite PDF](https://www.ma-la.com/tsugite/Tsugite_UIST20.pdf)

**WoodCrafter (arXiv:2612.09051)** 把装配体写成 \( P \) 个三维实体和 \( M \) 个声明节点。每个连接声明规范节点类型，例如 dado、mortise-and-tenon、dowel。互锁节点由宿主实体上互补的阴阳切削实现。检查项包括：不得重叠、必须接触、榫头或圆销必须填回卯口、实体必须合法。

来源：[WoodCrafter HTML](https://arxiv.org/html/2612.09051)

**Manual2Skill++ (arXiv:2510.16344)** 把连接实例写成：连接类型、连接件标识（榫卯时为空，因为节点本身就是连接）、零件 1 局部坐标系中的附着点位置与法向、零件 2 的对应附着特征。零件位姿由附着点对齐求出。

来源：[Manual2Skill++ HTML](https://arxiv.org/html/2510.16344v2)

这三篇论文的共同点是：零件不再用二维脚印表示，连接被提升为显式对象。

---

## 5. 对本课题：怎样才算「足够通用」

这是根据上文证据做出的设计建议，不是课题原文。

### 5.1 定库原则

1. **先定接口，再定外形。** 通用性来自接口能否在不同面上重复使用。
2. **零件库必须有限、可枚举。** 大模型只能稳定输出封闭集合里的类型名。
3. **用参数化长度，不要为每个长度单开一种零件。** 例如梁的截面固定，长度取 1/2/4/6 个网格单位。
4. **建筑专用件后加。** 飞檐、斗拱可以在基线能拼椅子和飞机之后再加，否则零件库会被古建造型绑死。
5. **传统榫卯名称只作接口别名，不作零件名。** 零件是「带接口的块」，榫卯是「两个接口如何配对」。

### 5.2 建议的最小零件族

下列清单是建议，不是任何一家产品的官方目录。目标是覆盖课题三个例子：椅子、飞机、小亭。

| 零件族 | 作用 | 建议参数 | 依据 |
|---|---|---|---|
| 方梁 `beam` | 横梁、机身、亭枋 | 截面固定，长度可变 | BioResources 的 scantling；Sing2sky 的梁；课题图中的横木 |
| 立柱 `post` | 椅腿、亭柱 | 截面固定，高度可变 | 课题图中的立柱；Sing2sky 的 multi-slot column |
| 板件 `panel` | 椅面、机翼、亭顶底板 | 长宽可变，厚度固定 | BioResources 的 board；椅子和飞机都需要面 |
| 节点块 `joint_block` | 十字、丁字、转角 | 预置 2/3/4 向接口 | Sing2sky 的 cross-slot / square connector；K'NEX 的多向连接件 |
| 可选造型件 `eave` 等 | 小亭屋面 | 基线之后再加 | Sing2sky 的飞檐；课题有小亭，但不是第一优先级 |

### 5.3 建议的最小接口族

| 接口类型 | 含义 | 可配对对象 |
|---|---|---|
| `tenon_end` | 杆端凸榫 | `mortise_end` 或 `mortise_face` |
| `mortise_end` | 杆端卯口 | `tenon_end` |
| `mortise_face` | 侧面或表面卯口 | `tenon_end` |
| `slot_cross` | 十字/半槽，用于交叉咬合 | 同规格 `slot_cross` |
| `slot_through` | 贯通槽，允许杆件穿过 | 匹配截面的梁或柱 |

配对规则要单独写成表：类型互补、截面匹配、法向相对、插入轴一致。课题评估里的「错误连接」就检查这张表。

Concave-Convex 的 30 种简化榫卯说明：接口种类可以多于 5 个，但寒假基线不必一上来做满。先让 4 到 5 种接口能稳定配对，比先收集传统名称更重要。

---

## 6. 替代 m×n 的表示

### 6.1 零件类型定义（库）

每个类型至少包含：

- `type_id`：封闭集合中的名字
- `family`：beam / post / panel / joint_block
- `size`：局部坐标系下的长宽高，单位为网格
- `ports`：接口列表。每个接口有 `port_id`、`kind`、局部位置、局部法向、插入轴、截面

### 6.2 零件实例（一次摆放）

每个实例至少包含：

- `id`
- `type_id`
- `position`：世界坐标 `(x, y, z)`
- `orientation`：三维朝向。可用 24 种正交旋转之一，或局部坐标轴到世界坐标轴的映射

不能再从 `h > w` 推出朝向。同一根梁可以沿 X、Y 或 Z 放置。

### 6.3 结构（一次设计）

一个结构 = 零件实例列表 + 连接列表。  
每条连接至少包含：零件 A、接口 A、零件 B、接口 B、节点类型。

这正好对应课题要求的「零件、位置、方向和连接关系」，也对应 Manual2Skill++ 的附着特征和 WoodCrafter 的类型化节点。

### 6.4 JSON 示例

下面是建议格式，不是课题规定格式。

```json
{
  "library_version": "sunmao-v0",
  "parts": [
    {
      "id": "p1",
      "type_id": "beam_4",
      "position": [0, 0, 0],
      "orientation": "x+"
    },
    {
      "id": "p2",
      "type_id": "post_4",
      "position": [1, 0, 1],
      "orientation": "z+"
    }
  ],
  "connections": [
    {
      "part_a": "p1",
      "port_a": "top_slot_1",
      "part_b": "p2",
      "port_b": "bottom_tenon",
      "joint": "slot_tenon"
    }
  ]
}
```

对应的类型定义可以另存为库文件，例如：

```json
{
  "type_id": "beam_4",
  "family": "beam",
  "size": [4, 1, 1],
  "ports": [
    {
      "port_id": "end_a",
      "kind": "tenon_end",
      "position": [0, 0.5, 0.5],
      "normal": [-1, 0, 0],
      "insert_axis": [-1, 0, 0],
      "section": [0.5, 0.5]
    },
    {
      "port_id": "top_slot_1",
      "kind": "slot_cross",
      "position": [1, 0.5, 1],
      "normal": [0, 0, 1],
      "insert_axis": [0, 0, 1],
      "section": [1, 1]
    }
  ]
}
```

检查程序据此判断：类型是否在库中、位姿后是否出界、实体是否非法重叠、接口是否配对、连接图是否连通。

---

## 7. 必须由小组自己决定、目前无法从资料推出的事项

后续已选定的零件目录、半格单位和世界尺寸，见 `study_notes/sunmao-luban-notch-scheme.md`。下面几条是写旧笔记时仍未冻结的事项。

1. 最终采用自拟零件库，还是临摹某一套实物积木。课题没有指定实物。
2. 网格单位和世界尺寸。BrickGPT 用 20×20×20，榫卯课题没有给对应数字。
3. 是否允许非正交角度。Tsugite 支持非正交交角，但积木课题基线用正交更稳。
4. 连接是只写在 `connections` 里，还是由几何自动推断。课题要求输出连接关系，建议显式写出。
5. 小亭是否必须出现飞檐等造型件。基线可以先用梁、柱、板拼出亭的结构特征。

---

## 8. 来源

### 课题与 BrickGPT

- 课题介绍：`/mnt/d/Documents/xwechat_files/wxid_iokw5yglkovc22_76a4/msg/file/2026-12/27年寒假线下课题介绍.docx`
- 课题配图：`/tmp/winter_topics_media/image4.png`
- BrickGPT 论文：https://arxiv.org/html/2505.05469
- BrickGPT 代码：`BrickGPT/src/brickgpt/data/brick_structure.py`，`brick_library.json`，`models/brickgpt.py`

### 榫卯分类与博物馆

- Shang et al., 2024, BioResources：https://bioresources.cnr.ncsu.edu/resources/a-systematic-classification-and-typological-assessment-method-for-mortise-and-tenon-joints/
- 故宫博物院，夹头榫：https://www.dpm.org.cn/collection/gear/231887.html
- 故宫博物院，走马销：https://www.dpm.org.cn/lemmas/240927.html

### 产品与积木系统

- Sing2sky：https://sing2sky.com/product/architecture-mortise-tenon-building-set/
- 晚峰集贤亭：https://www.wut6muk6woodliving.com/product-page/%E6%99%9A%E5%B3%B0%E8%A5%BF%E6%B9%96%E9%9B%86%E8%B3%A2%E4%BA%AD%E6%A6%AB%E5%8D%AF%E7%A9%8D%E6%9C%A8%E5%8E%9F%E6%9C%A8%E7%89%88
- Concave-Convex：https://competition.adesignaward.com/ada-winner-design.php?ID=150812
- Everwood Friends Notch Blocks：https://everwoodfriends.com/collections/notch-blocks
- Guidecraft Notch Blocks：https://guidecraft.com/en-int/products/guidecraft-notch-blocks-set-89-pc
- K'NEX：https://knexco.com/

### 计算表示

- Tsugite：https://www.ma-la.com/tsugite.html ，PDF https://www.ma-la.com/tsugite/Tsugite_UIST20.pdf
- WoodCrafter：https://arxiv.org/html/2612.09051
- Manual2Skill++：https://arxiv.org/html/2510.16344v2

## 未核实

- 课题配图对应哪一套商业积木：文档未写，未核实。
- 晚峰产品的逐件零件清单：官方零售页未公布，未核实。
- Concave-Convex 的 30 种榫卯完整几何定义：获奖页未给出，未核实。
- K'NEX 精确杆长毫米数：本次主要依据官网定性描述和用户组页面，未逐条核对厂商零件表。
