# 用 Codex 读取本机 Blender 场景

Codex 通过标准输入输出启动 MCP 服务，服务再通过回环 TCP 连接 Blender 插件。SpeedMaker 本次复用了已安装的 **MCP for Blender** 插件 1.6（协议 5），与 PyPI 的 `blender-mcp==1.9.1` 随包插件 SHA-256 一致。上游现用项目名为 `ahujasid/mcp-for-blender`。[上游项目](https://github.com/ahujasid/mcp-for-blender) · [对应版本和安装说明](https://pypi.org/project/blender-mcp/1.9.1/)

## 启用

1. 在终端运行 `codex mcp get blender`，在 Blender 的 **Edit → Preferences → Add-ons** 搜索 **MCP for Blender**。已有兼容配置可直接做下方只读验收。下面的命令适用于 macOS/Linux，要求终端能找到 `codex`、`uvx`，验收脚本另需 Python 3.10+。
2. 缺少 Blender 插件时，在终端执行下面的安装命令，然后在 Blender 的插件列表中勾选 **MCP for Blender**。如安装了多个 Blender 版本，可在命令末尾加 `--addons-dir` 并传入目标版本的 `scripts/addons` 路径。

   ```sh
   uvx --from blender-mcp==1.9.1 blender-mcp install-addon
   ```

3. Codex 缺少该服务时执行以下命令。它把 `uvx` 的绝对路径和版本写入当前用户的 Codex 配置。首次解析软件包需要下载依赖。[Codex MCP 配置](https://developers.openai.com/codex/mcp/)

   ```sh
   codex mcp add blender --env BLENDER_HOST=127.0.0.1 --env BLENDER_PORT=9876 \
     --env DISABLE_TELEMETRY=true -- "$(command -v uvx)" --from blender-mcp==1.9.1 blender-mcp
   codex mcp get blender
   ```

4. 在**目标 Blender 实例**的 3D 视图按 `N`，打开 **MCP for Blender** 面板。插件可在启用时自动启动。若已显示 **Connected on port 9876**，直接进入新 Codex 会话。若未启动，确认端口后点 **Connect to MCP server**。插件端口保持回环监听。

## 在独立样件上做只读验收

保留正在工作的 Blender 窗口，用另一个进程打开默认场景。下面是 macOS 的复现方式。它以出厂场景启动，显式启用已安装的插件，给第二个实例使用空闲端口 `19876`。在该实例中设置两个标记，全程无需保存工程。若端口已有监听，请另选空闲端口并同步修改两处命令。

```sh
/Applications/Blender.app/Contents/MacOS/Blender --factory-startup --offline-mode \
  --addons blender_mcp --python-expr 'import bpy; bpy.ops.blendermcp.stop_server(); s=bpy.context.scene; s.blendermcp_port=19876; s.name="SpeedMaker_Check"; bpy.data.objects["Cube"].name="SM_TestCube"; bpy.ops.blendermcp.start_server()'
```

确认新窗口的面板显示 **Connected on port 19876**，然后在另一终端运行以下命令。脚本直接在新建的 Codex app-server 临时会话中调用 `get_scene_info`，只读取场景摘要，不发起模型对话。`--port` 仅在此次验收中覆盖 Codex 配置的端口。下面的 macOS 命令还限制验收进程只能向回环地址建立 IP 连接；请先用 `uvx --from blender-mcp==1.9.1 blender-mcp --help` 缓存依赖。接口已在 Codex CLI 0.174.0 验证。

```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))(allow network-outbound (remote ip "localhost:*"))' \
  python3 "$HOME/.agents/skills/speedmaker/scripts/check_blender_mcp.py" \
  SpeedMaker_Check SM_TestCube --port 19876
```

通过时应看到 `SpeedMaker_Check / SM_TestCube  MESH  [0.0, 0.0, 0.0]`。校验完毕关闭独立窗口，丢弃临时场景。若返回连接错误，核对插件面板的监听端口和 Codex 的 `BLENDER_PORT`。若场景或对象不匹配，检查连接的实例和命名。该版本的场景摘要最多列出 10 个对象，默认场景足以容纳此样件。

正式使用时，在目标实例确认端口，打开新 Codex 会话，用 `$speedmaker 先通过 Blender MCP 读取当前场景并列出角色和骨架对象` 开始。接入验收只覆盖读取。绑定、关键帧、渲染或 GLB 导出按各自的产物验证。
