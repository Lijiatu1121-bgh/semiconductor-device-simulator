# DESIGN.md — 半导体器件特性交互式仿真台 · 结项汇报

## 一、全局视觉约定

### ① 画布与安全区
- 画布 1280×720
- padding 上下 60 / 左右 60，内容区 1160×600
- 页脚落位 y=670（页码 + 汇报名），封面/封底不加

### ② 配色（学术宝蓝 + 白底）
| 槽位 | Hex | 用途 |
|---|---|---|
| 主色 | `#1E4FA8` | 顶条、编号块、图表主序列 |
| 辅色 | `#3D7BD9` / `#E8EFF8` | 描边、卡片浅底、图表第二序列 |
| 强调 | `#D9534F` | 关键偏差、异常值（≤3%） |
| 正文 | `#1A2230` / `#4A5568` / `#8B97A8` | 主 / 副 / 辅助 |
| 底色 | `#FFFFFF` | 全篇主底 |
| 辅底 | `#F7F9FC` | 表头、局部卡片 |
| 细线 | `#D6DCE5` | 分区线、表格线 |

纪律：蓝族 20–40%，白底 ≥60%，红+黄 ≤5%，金色 0。

### ③ 字体系统
- 中文：思源黑体（Source Han Sans）
- 西文/数字：Arial
- 阶梯：封面主标 60 / 封面副标 26 / 页主标 34 / 卡内小标 24 / 正文 20 / 表格 17 / KPI 72 / 注释 14

### ④ 视觉母题
- **顶部深蓝标题条**（高 72px，白字主标 + 右侧章节号与英文名），除封面/封底外全篇复用
- 标题条下方一条**信息横幅**（浅蓝底 `#E8EFF8` + 左侧 3px 主色竖条），承载本页核心论断
- 页脚右侧页码 `NN / 10`

### ⑤ 配图清单
本 deck 为工具类技术汇报，不使用摄影/L1 位图；视觉承载为**原生图表、表格、SVG 结构图**，符合学术场景"证据优先"要求。

| 载体 | 类型 | 使用页 |
|---|---|---|
| 四器件模型表 | Table | P3 |
| 分层架构图 | Box 分层 | P4 |
| 参数提取结果表 | Table | P5 |
| 正/反向曲线对比 | SVG 手绘 | P6 |
| KPI 三联数 | 大数字 | P7 |
| 验证数据表 | Table | P7 |
| 缺陷返工表 | Table | P9 |

## 二、逐页字段表

### P1 封面
- type: cover / role: hero / rhythm: peak / layout: 居中偏左式学术封面
- visual: 无位图；右侧细线装饰
- visual_role: atmosphere / density: 字数约 40 / 图 0 / 留白约 45%
- anti_pattern: 禁止出现任何数据指标；禁止放校徽以外的装饰插画
- description: 中文主标「半导体器件特性交互式仿真台」，英文副标 Semiconductor Device Characteristic Interactive Bench，一行说明「把晶体管图示仪搬进浏览器：四类器件特性可调、可视、可反算」，信息层为学院、姓名、日期。

### P2 研究背景与问题
- type: content / role: supporting / rhythm: valley / layout: 信息横幅 + 2×2 痛点矩阵
- visual: 2×2 关键词矩阵 / visual_role: evidence
- density: 字数约 200 / 图 0 / 留白约 15%
- anti_pattern: 禁止写成「随着电子技术发展」式万能句；禁止四条痛点等权平铺而无优先级
- description: 横幅点明「实验教学缺的不是公式，是能反复试错的器件」。四格分别陈述：晶体管图示仪数量不足导致一次实验只测一两个器件；教材给结论不给机理（V_F≈0.7V 从何而来）；温度特性在本科实验中几乎不做；学生测完数据不会反算参数、无法判断自己测得对不对。

### P3 作品定位与四类器件模型
- type: content / role: supporting / rhythm: valley / layout: 左文右表（4:6）
- visual: Table（器件 / 物理模型 / 可调参数）/ visual_role: evidence
- density: 字数约 220 / 表 1 / 留白约 12%
- anti_pattern: 禁均分两栏；禁把四个器件做成四张等大卡片
- description: 左侧说明作品定位——面向《模拟电子技术》的教学级仿真工具，单文件零依赖、断网可演示；右侧表格逐行给出二极管（Shockley + Rs 迭代 + 软击穿）、BJT（I_B 参变量族 + 厄利效应）、MOSFET（平方律 + 沟道长度调制）、温度效应（0–100℃ 族）的模型与参数。

### P4 技术实现
- type: content / role: supporting / rhythm: valley / layout: 分层架构图 + 右侧决策列表
- visual: Box 四层结构图 / visual_role: evidence
- density: 字数约 190 / 图 1 / 留白约 18%
- anti_pattern: 禁止画成无限嵌套的方块迷宫；禁止只列技术栈不解释为什么
- description: 左侧四层架构（物理层 → 绘图层 → 分析层 → 交互层）；右侧四条关键决策：零依赖单文件（防 CDN 失效与断网）、牛顿迭代解隐式二极管方程、对数纵轴（跨 6 个数量级）、分析结果签名缓存（避免 mousemove 高频重算）。

### P5 核心功能：参数提取引擎
- type: content / role: hero / rhythm: peak / layout: 左表右论断
- visual: Table（提取项 / 方法 / 典型结果）/ visual_role: anchor
- density: 字数约 230 / 表 1 / 留白约 15%
- anti_pattern: 禁止把参数提取说成「AI 分析」；禁止只讲功能不讲为什么重要
- description: 这是作品的核心差异点——不调用任何服务，从曲线数值反算器件参数：V_F@1mA 与动态电阻（1mA 邻域差分）、厄利电压（V_CE 外推）、跨导 g_m（相邻曲线差分）、温度系数（多温度 V_F 线性拟合）、击穿电压（1mA 判据反向扫描）。右侧给出一句关键分工：确定性物理量交给本地计算（可复现、可验证），开放性解释才交给模型。

### P6 双视角设计与交付物
- type: content / role: supporting / rhythm: valley / layout: 左右两区（5:5）
- visual: SVG 正/反向曲线对比 / visual_role: evidence
- density: 字数约 180 / 图 1 / 留白约 20%
- anti_pattern: 禁止把正反向画在同一坐标系里（量级差两个数量级）
- description: 左区用两条示意曲线说明——正偏导通压降 0.6V 量级、反偏击穿 60V 量级，相差两个数量级，必须分视角；这也是工程上分开测量正反向特性的惯例。右区列三项交付能力：21 组真实型号预设（1N4148/1N4007/1N5819/LED、2N3904/S8050 等）、实测散点叠加、一键导出 A4 实验报告（含曲线图、参数表、解读，可直接打印 PDF）。

### P7 验证结果
- type: content / role: hero / rhythm: peak / layout: KPI 三联数 + 数据表
- visual: 大数字 + Table / visual_role: anchor
- density: 字数约 150 / 表 1 / 留白约 18%
- anti_pattern: 禁止只报喜不报偏差；禁止把设定值当作测量结果呈现
- description: KPI 三个：V_F@1mA 0.649 V、BJT 实际增益 128、击穿电压 61.55 V。下方表格逐项对比提取值与设定/参考值及偏差，明确标注 V_F 偏差 <1%、β 偏差 +6.7%（厄利效应所致）、g_m 偏差 +8.8%（λ 修正）、击穿电压系统偏差 2.6%（1mA 判据所致）。

### P8 AI 使用方式
- type: content / role: supporting / rhythm: valley / layout: 表格 + 底部方法条
- visual: Table（环节 / AI 承担 / 人工判断）/ visual_role: evidence
- density: 字数约 210 / 表 1 / 留白约 15%
- anti_pattern: 禁止写成「借助 AI 高效完成」的空话；禁止不区分 AI 做了什么和我做了什么
- description: 五行表格：模型建立、代码生成、缺陷定位、参数标定、文案撰写。明确 AI 在「写代码」上高效、在「这个数值对不对」上不可靠；参数标定一行注明 AI 生成的初值偏差明显，最终由人工反算 Is=2e-9、n=1.9 使 V_F 落回 0.65V。

### P9 开发迭代与缺陷修复
- type: content / role: supporting / rhythm: valley / layout: 三行返工表 + 结论条
- visual: Table / visual_role: evidence
- density: 字数约 200 / 表 1 / 留白约 15%
- anti_pattern: 禁止把缺陷隐藏或轻描淡写；禁止写成「不断优化」这类无信息量表述
- description: 三行表格记录三次实质性返工：ranges 未合并导致全量 NaN（图表从未正确渲染）；击穿电压提取方向错误（起点已在击穿态，正序查找恒失败）；BJT 函数体与参数定义脱节（电流全 NaN）。结论条写清教训：语法检查对单文件作品毫无意义，验证方式必须升级为无头浏览器实际渲染。

### P10 结论与展望
- type: ending / role: supporting / rhythm: valley / layout: 三栏结论 + 局限 + 展望
- visual: 无 / visual_role: evidence
- density: 字数约 180 / 图 0 / 留白约 25%
- anti_pattern: 禁止致谢式收尾；禁止把局限写成变相自夸
- description: 三条结论（可交互替代设备依赖、参数可反算、零依赖可演示）；两条局限（模型为教学级简化，未含自热与高频效应；预设参数取自手册典型值，个体差异未覆盖）；一条展望（扩展至 BJT 频率特性与 MOSFET 亚阈值区）。
