# LUMOS 3D Print Engineering · V1.1
**从创意到可生产的 3D 打印产品 · From design concept to verified FDM product**

这是一个可由 Codex / 兼容 Agent Skills 格式的工具调用的工程工作流。它将产品设计、3D建模、彩色拆件、装配结构、打印验证、实际打样反馈和工程交付串联起来。此次版本只包含第1–6项，不包含商品图片加工、宣传视频、上架或商业化。不是万能自动建模器，也不替代原生 CAD、切片软件、安全测试或实物打样。

## 核心方法 / Core principle
> 拆件之前保留完整的原始模型；拆件之后先在数字环境中重新装配实际导出的零件，再交付打印；根据实际打印反馈局部修改并复测。

外观预留的阴影缝不等同于结构空洞。可在外观保留自然分界，内部采用共形贴合、定位和可执行的装配路径。数字复装验证、真实切片验证、物理首件验证、工程放行分别记录。

## 功能模块 / Workflow
| 阶段 | 处理内容 / Outputs |
|---|---|
| 01 创意和需求 | 参考图、用途、尺寸、原型、目标用户、成本假设 |
| 02 工程建模 | CAD或有机网格、保留原始完整模型、真实五金接口及纹理 |
| 03 结构与拆件 | 共同母体互补切割、榫卯卡扣、磁铁、电线通道、灯壳底座、完整条纹环 |
| 04 数字复装验收 | 重新导入实际导出网格、六视图及剖面、装配间隙、碰撞和插入顺序 |
| 05 切片与首件 | 板位、材料、支撑、实际切片、尺寸试块与实物测试 |
| 06 交付与迭代 | STL/3MF/源文件、装配图和动画、版本记录、仅替换修复件 |

## 快速开始 / Quick start
### 安装为可调用 Skill
- 将完整的 `lumos-3d-print-workflow/` 文件夹复制到你的工具支持的 skills 目录。对于 Codex 的传统用户级目录，Windows 可使用 `%USERPROFILE%\.codex\skills\`，macOS/Linux 可使用 `~/.codex/skills/`。不要只复制 SKILL.md；脚本和参考资源也要一起复制。其他支持 Agent Skills 的平台按其对应安装方式导入该目录。
- 调用示例：`$lumos-3d-print-workflow`，在指令里提供当前模型、参考图、目标尺寸或实际打印缺陷。例如：

> 基于最新3MF修复抱枕和身体相接位置，保持外观自然缝隙、内部分件贴合，原来不受影响的零件禁止改变。重新组装导出件，检查六视图、剖面、插入路径、给出仅需要补打的零件与完整3MF。

### 可执行工具（本地）
Python 3.10+、NumPy、SciPy，装配数字测试需要 Blender 4.x（应能在命令行运行）。从仓库根目录运行：
```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python lumos-3d-print-workflow/scripts/make_demo.py demo
python lumos-3d-print-workflow/scripts/mesh_audit.py demo/a.stl --output demo/mesh.json
python lumos-3d-print-workflow/scripts/inspect_3mf.py demo/cube.3mf --output demo/3mf.json
blender -b -t 2 --python-exit-code 1 --python lumos-3d-print-workflow/scripts/assembly_audit.py -- --manifest demo/assembly-pass.json --output demo/fit.json
python lumos-3d-print-workflow/scripts/release_gate.py demo/evidence-pending.json --target production
```
最后一条应拒绝生产放行：该合成示例没有真实打印证据。另有故意破洞网格和干涉装配样例，测试应发现错误而不是把所有输入判为通过。如果未安装 Blender，纯 Python 测试可跑，装配测试会明确跳过；不是装配合格。
 
| 工具 | 能做什么 | 不代表 |
|---|---|---|
| mesh_audit.py | STL 实际字节哈希、尺寸、连通、边界、非流形、退化、重复、方向和体积 | 全部壁厚/自交、实际可打印或可组装 |
| inspect_3mf.py | 3MF资源及引用、矩阵记录、版本之间模型资源哈希对比 | 原生切片工程可用或几何完全无错 |
| assembly_audit.py | 以明确毫米装配坐标复装 STL；声明的关键姿态布尔干涉体积、间隙射线 | 全连续路径或任意位置间隙已自动验证 |
| release_gate.py | 审查各环节证据记录是否齐备，文件和可选哈希 | 质量认证或人类验收 |

测试和操作说明见 `lumos-3d-print-workflow/references/validation.md`。工程师应补全所有关键接口和姿态，保存六面图和真实剖面，采用实际打印机/耗材进行切片与复装。 

## 仓库结构 / Repository layout
```text
lumos-3d-print-workflow/
  SKILL.md
  agents/openai.yaml
  references/                 # 六阶段工程标准及修复反馈规范
  assets/                      # 项目与工程验收记录模板
  scripts/                     # 可运行的质量验收工具
tests/                         # 合成几何正反例测试
.github/workflows/tests.yml    # GitHub Actions 基础测试
requirements.txt
README.md
```

## 上传 GitHub / Publishing
可直接将本压缩包解压为新仓库；建议名称 `lumos-3d-print-workflow`。在 GitHub 新建**私有仓库**（若确认公开范围与授权，再改为公开），选择上传文件或使用自己的 Git 环境：
```sh
git init
git add .
git commit -m "Initial LUMOS 3D print workflow skill"
git branch -M main
git remote add origin https://github.com/YOUR-ACCOUNT/lumos-3d-print-workflow.git
git push -u origin main
```
不要加入任何私有产品 CAD、实际客户设计、报价、个人资料、品牌素材或 API 密钥。此仓库仅包含流程和合成测试，不包含真实产品模型。当前未授予第三方开源许可；所有者若希望开源分享代码和文档，应先确认授权范围并选择适用许可证。GitHub 仅作为发布和版本管理渠道，不要求将成品设计文件公开。

## English summary
A reusable agent skill for FDM product engineering, including complementary splits, mechanical/electrical accommodation, actual-export reassembly, evidence-based validation, manufacturing handoff. Marketing and listing are outside this engineering skill. The tools provide scoped checks, not automatic CAD generation or product certification. Keep proprietary designs private. Install the full skill folder; run the scripts with Python and Blender as described above.

## 六阶段运行方式（同一个 Skill，也可单独执行某一阶段）
在调用 `$lumos-3d-print-workflow` 时指定第1至6阶段或全部流程。默认按需求调用相关阶段，但如果发生拆件、结构修改或导出更改，第4阶段的复装验收不得跳过。第5阶段真实切片和首件测试在工具、材料和实物条件未满足时标为待验证，不得承诺可批量生产。第6阶段只输出工程资料与真实模型的分解/装配动画，不包含商业宣传。
