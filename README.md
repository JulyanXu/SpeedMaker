# SpeedMaker

SpeedMaker 是给 Codex 用的中文 3D 制作技能。给它角色工程、装配草图或产品母版，它会按观众的使用方式选择工具。做角色动画，交付影片和可编辑工程。做培训或产品演示，交付能在浏览器里拆解零件、切换喷涂或播放开盖动作的网页。

![首版 three.js 装配样件。底盘固定，金色中盘向上移动，青色上盘移得更远。随后三盘回到装配位置。](docs/media/assembly.gif)

**先玩一下**　[下载三件式装配 HTML](examples/assembly.html)（文件页右上角的 **Download raw file**），联网后双击打开。拖动可旋转视角，点「拆解」看三件的相对位置，再点「复位」。上图取自同一份网页，沿用了首版样件的几何和位移。

## 安装并试用

在装有 Codex 和 Git 的 macOS 或 Linux 上，用终端运行下面三行。

```sh
git clone --depth 1 https://github.com/JulyanXu/SpeedMaker.git &&
mkdir -p "$HOME/.agents/skills" &&
cp -R SpeedMaker/speedmaker "$HOME/.agents/skills/"
```

在想保存作品的目录新开 Codex 会话，粘贴下面这句话。这个练习用基本体建模，无需自备模型或安装 Blender。

```text
$speedmaker 用 three.js 做一个培训用的三件式装配网页：底盘固定，中盘和上盘沿竖直方向拆开。让观众能拖动旋转、点击拆解和复位。完成后打开网页，连续拆解和复位三次，告诉我从哪个文件开始看。
```

## 按交付物选路线

| 观众要做什么 | 制作路线与交付物 | 第一步怎么验 |
| --- | --- | --- |
| **看角色表演**，例如抬手时的肩肘特写 | **Blender** 绑定、打光、渲染，交付影片和可编辑工程 | 用变形最大的姿势渲染一帧，确认关节与画质后再渲染整段 |
| **亲手拆装**，用于培训讲解或结构演示 | **three.js** 直接加载可用的网页模型，或用基本体搭建装配，交付交互网页 | 拆开一组零件，连续复位，检查零件能否准确回到起点 |
| **近看产品、切换喷涂或播放开盖动作**，手里有待整理的高精度母版 | **Blender → GLB → three.js**，先准备实时模型，再交付模型和选件网页 | 先导出一个盖板，核对铰链转轴，确认换色只影响盖板 |

## 看实际样件

| 样件 | 已验证的范围 |
| --- | --- |
| [单骨骼蒙皮短片 · MP4](examples/arm.mp4) | Cycles 渲染 8 帧，192 × 128、8 fps、1 秒。可逐帧查看姿态变化和首尾回位。 |
| [三件式装配 · HTML](examples/assembly.html) | 首版在 Chrome 连续拆解、复位三轮，复位后的零件坐标和画布截图都与初始状态一致。 |
| [铰链盖板 · GLB](examples/product.glb) | 4,520 字节，含 `Body → Hinge → Lid` 层级和 `OpenLid` 动作。首版在网页中验证了铰链转动和盖板单独换色。 |

样件覆盖了制作与交互流程。正式角色的写实效果、产品母版的细节保真度、装配尺寸和目标设备性能，需要用项目素材和设备另行验收。[查看实测环境、结果与范围](docs/validation.md)

## 深入使用与反馈

- 想让 Codex 读取本机 Blender 工程，先用独立场景确认连对实例。[Blender MCP 配置与只读验收](speedmaker/references/blender-mcp.md)
- 已有产品母版，准备做网页选件时，可按指南核对节点、转轴、材质和动画。[Blender 到 three.js 的 GLB 交接步骤](speedmaker/references/blender-to-web.md)
- 想调整制作要求，可以查看技能如何选择路线、测试作品和整理交付文件。[完整技能说明](speedmaker/SKILL.md)
- 遇到安装或制作问题，请附上使用的系统、Codex 或 Blender 版本、调用语句，以及预期和实际结果。[到 GitHub Issues 反馈](https://github.com/JulyanXu/SpeedMaker/issues)
