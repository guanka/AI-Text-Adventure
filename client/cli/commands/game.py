import asyncio
from typing import Optional
from client.cli.api_client import GameAPIClient, GameResponse
from client.cli.render import Renderer
from client.cli.config import Config

BUILTIN_COMMANDS = {
    "look": "查看当前场景",
    "l": "look",
    "inventory": "查看背包",
    "i": "inventory",
    "status": "查看状态",
    "s": "status",
    "help": "显示帮助",
    "h": "help",
    "quit": "退出游戏",
    "q": "quit",
}

async def save_game(api_client: GameAPIClient, session_id: str, save_name: Optional[str] = None):
    """Explicitly save current session with optional save name"""
    result = await api_client.save_session(session_id, save_name)
    # Basic feedback
    print(f"Saved session {session_id} -> {result.get('path', '')}")
    if result.get("save_time"):
        print(f"Time: {result['save_time']}")


async def load_game(api_client: GameAPIClient, session_id: str, renderer: Renderer):
    """Load a saved game into server state"""
    data = await api_client.load_save(session_id)
    # Show basic information to user
    renderer.story(f"Loaded save for session {session_id}.")
    if isinstance(data, dict):
        save_name = data.get("save_name")
        if save_name:
            renderer.story(f"Save name: {save_name}")
    # Let user continue with session_id to resume gameplay via existing flow
    return data

async def game_loop(api_client: GameAPIClient, session_id: str, renderer: Renderer):
    """游戏主循环"""
    while True:
        user_input = input("\n> ").strip()
        
        if not user_input:
            continue
        
        # 解析输入
        if user_input.lower() in ["q", "quit"]:
            renderer.story("=" * 40)
            renderer.story(f"Session ID: {session_id}")
            renderer.story("=" * 40)
            renderer.story("感谢游玩！")
            break
        elif user_input.lower() in ["session"]:
            renderer.story(f"当前 Session ID: {session_id}")
        elif user_input.lower() in ["h", "help"]:
            renderer.story("可用命令: look, inventory, status, quit")
            renderer.story("或者输入数字选择选项")
            continue
        elif user_input.lower() in ["l", "look"]:
            try:
                response = await api_client.send_command(session_id, "look")
                renderer.story(response.story)
                renderer.choices(response.choices)
            except Exception as e:
                renderer.error(f"获取场景失败: {e}")
            continue
        elif user_input.lower() in ["i", "inventory"]:
            try:
                response = await api_client.send_command(session_id, "inventory")
                renderer.story(response.story)
            except Exception as e:
                renderer.error(f"获取背包失败: {e}")
            continue
        elif user_input.lower() in ["s", "status"]:
            try:
                response = await api_client.send_command(session_id, "status")
                renderer.status(response.status)
            except Exception as e:
                renderer.error(f"获取状态失败: {e}")
            continue
        elif user_input.isdigit() and 1 <= int(user_input) <= 9:
            choice_idx = int(user_input) - 1
            try:
                response = await api_client.make_choice(session_id, choice_idx)
                renderer.story(response.story)
                renderer.choices(response.choices)
            except Exception as e:
                renderer.error(f"选择失败: {e}")
            continue
        else:
            # 发送给 AI 处理
            try:
                response = await api_client.send_command(session_id, user_input)
                renderer.story(response.story)
                renderer.choices(response.choices)
            except Exception as e:
                renderer.error(f"命令执行失败: {e}")
            continue

async def start_new_game(config: Config, username: str, job: str, renderer: Renderer):
    """开始新游戏"""
    api_client = GameAPIClient(config.server_url)
    try:
        response = await api_client.start_game(username, job)
        renderer.story("=" * 40)
        renderer.story(f"Session ID: {response.session_id}")
        renderer.story("=" * 40)
        renderer.story(response.story)
        renderer.status(response.status)
        renderer.choices(response.choices)
        await game_loop(api_client, response.session_id, renderer)
    except Exception as e:
        renderer.error(f"游戏启动失败: {e}")
    finally:
        await api_client.close()

async def continue_game(config: Config, session_id: str, renderer: Renderer):
    """继续游戏"""
    api_client = GameAPIClient(config.server_url)
    try:
        await api_client.load_save(session_id)
        response = await api_client.send_command(session_id, "look")
        renderer.story("=" * 40)
        renderer.story(f"Session ID: {session_id}")
        renderer.story("=" * 40)
        renderer.story(response.story)
        renderer.status(response.status)
        renderer.choices(response.choices)
        await game_loop(api_client, session_id, renderer)
    except Exception as e:
        import traceback
        renderer.error(f"继续游戏失败: {e}")
        traceback.print_exc()
    finally:
        await api_client.close()
