"""Read a known Blender fixture through a fresh Codex app-server thread."""

import argparse
import asyncio
import json
import sys


async def check(args):
    command = [
        "codex", "app-server", "--stdio", "-c", "analytics.enabled=false",
        "-c", 'mcp_servers.blender.env.BLENDER_HOST="127.0.0.1"',
        "-c", 'mcp_servers.blender.env.DISABLE_TELEMETRY="true"',
    ]
    if args.port is not None:
        command += ["-c", f'mcp_servers.blender.env.BLENDER_PORT="{args.port}"']
    proc = await asyncio.create_subprocess_exec(
        *command, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        limit=16 * 1024 * 1024,
    )

    async def send(message):
        proc.stdin.write((json.dumps(message) + "\n").encode())
        await proc.stdin.drain()

    async def request(number, method, params):
        await send({"id": number, "method": method, "params": params})
        while line := await proc.stdout.readline():
            reply = json.loads(line)
            if reply.get("id") == number:
                if "error" in reply:
                    raise RuntimeError(f"{method}: {reply['error']}")
                return reply["result"]
        raise RuntimeError(f"Codex 在 {method} 返回前已退出")

    try:
        await request(1, "initialize", {
            "clientInfo": {"name": "speedmaker", "version": "1"},
            "capabilities": {"experimentalApi": True},
        })
        await send({"method": "initialized"})
        thread = await request(2, "thread/start", {
            "ephemeral": True, "sandbox": "read-only", "approvalPolicy": "never",
        })
        response = await request(3, "mcpServer/tool/call", {
            "threadId": thread["thread"]["id"], "server": "blender", "tool": "get_scene_info",
            "arguments": {"user_prompt": "只读核对临时场景与样件标记。"},
        })
        raw = response["content"][0]["text"]
        if response.get("isError") or not raw.lstrip().startswith("{"):
            raise RuntimeError(raw)
        scene = json.loads(raw)
        if scene.get("name") != args.scene:
            raise RuntimeError("场景标记不匹配，请核对 Blender 实例和端口")
        obj = next((o for o in scene["objects"] if o["name"] == args.object), None)
        if obj is None:
            raise RuntimeError("返回对象列表中缺少样件标记")
        print(f"{scene['name']} / {obj['name']}  {obj['type']}  {obj['location']}")
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), timeout=5)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", help="expected scene name")
    parser.add_argument("object", help="expected fixture object name")
    parser.add_argument("--port", type=int, help="Blender port for this test thread")
    try:
        asyncio.run(asyncio.wait_for(check(parser.parse_args()), timeout=60))
    except (OSError, RuntimeError, ValueError, asyncio.TimeoutError) as exc:
        sys.exit(f"Blender MCP 读取失败：{exc or '超时'}")
