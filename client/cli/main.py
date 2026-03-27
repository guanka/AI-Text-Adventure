import typer
import asyncio
from typing import Optional
from client.cli.config import ConfigManager, Config
from client.cli.render import Renderer, PlainRenderer, RichRenderer
from client.cli.commands.game import start_new_game, save_game, load_game

app = typer.Typer(help="AI Game CLI - 文字冒险游戏命令行客户端")

_config_manager = ConfigManager()
_config: Config = _config_manager.load()


def get_renderer() -> Renderer:
    if _config.style == "plain":
        return PlainRenderer()
    return RichRenderer()


JOBS = [
    ("1", "warrior", "战士", "高生命值，物理攻击系"),
    ("2", "mage", "法师", "高魔法值，奥术攻击系"),
    ("3", "priest", "牧师", "治疗与buff，驱邪"),
    ("4", "summoner", "召唤师", "召唤生物协助战斗"),
    ("5", "mechanic", "机械师", "机械与陷阱，机关术"),
    ("6", "orc", "兽人战士", "野蛮之力"),
    ("7", "necromancer", "亡灵法师", "暗黑魔法"),
    ("8", "shadow_hunter", "暗影猎人", "潜行与暗杀"),
]

@app.command()
def start(
    username: str = typer.Option(..., prompt=True, help="玩家名称"),
):
    """开始新游戏"""
    # 显示职业选择菜单
    typer.echo("\n=== 选择职业 ===")
    for num, job_id, job_name, job_desc in JOBS:
        typer.echo(f"  [{num}] {job_name} - {job_desc}")
    typer.echo()
    
    job_choice = typer.prompt("请输入职业编号", default="1")
    
    selected_job = "warrior"
    for num, job_id, job_name, job_desc in JOBS:
        if job_choice == num:
            selected_job = job_id
            break
    
    typer.echo(f"\n正在开始新游戏... 玩家: {username}, 职业: {selected_job}")
    renderer = get_renderer()
    asyncio.run(start_new_game(_config, username, selected_job, renderer))


@app.command()
def save(
    session_id: str = typer.Option(..., prompt=True, help="Session ID to save"),
    save_name: Optional[str] = typer.Option(None, help="Optional save name")
):
    """Explicitly save a session via API"""
    typer.echo(f"Saving session {session_id}...")
    from client.cli.api_client import GameAPIClient
    api_client = GameAPIClient(_config.server_url)
    asyncio.run(save_game(api_client, session_id, save_name))


@app.command(name="load")
def load(session_id: str = typer.Option(..., prompt=True, help="Session ID to load")):
    """Load a saved session into server state"""
    typer.echo(f"Loading save for session {session_id}...")
    from client.cli.api_client import GameAPIClient
    api_client = GameAPIClient(_config.server_url)
    renderer = get_renderer()
    asyncio.run(load_game(api_client, session_id, renderer))
    typer.echo("Save loaded. Use 'continue' with the session_id to resume the game.")

@app.command(name="continue")
def continue_game(
    session_id: str = typer.Option(None, "-s", "--session", help="Session ID to continue")
):
    """继续游戏"""
    if not session_id:
        session_id = input("请提供 session_id：")
    typer.echo(f"继续游戏... (Session: {session_id})")
    renderer = get_renderer()
    from client.cli.commands.game import continue_game as continue_game_func
    asyncio.run(continue_game_func(_config, session_id, renderer))


@app.command()
def config_show():
    """显示当前配置"""
    typer.echo(f"服务器地址: {_config.server_url}")
    typer.echo(f"输出样式: {_config.style}")
    typer.echo(f"用户名: {_config.username}")


@app.command()
def sessions():
    """列出所有保存的游戏"""
    from client.cli.api_client import GameAPIClient
    api_client = GameAPIClient(_config.server_url)
    try:
        saves = asyncio.run(api_client.list_saves())
        if not saves:
            typer.echo("没有保存的游戏")
            return
        typer.echo("\n=== 保存的游戏 ===")
        for save in saves:
            typer.echo(f"  Session ID: {save.get('session_id', 'N/A')}")
            typer.echo(f"  玩家: {save.get('username', 'N/A')}")
            typer.echo(f"  职业: {save.get('job', 'N/A')}")
            typer.echo(f"  保存时间: {save.get('save_time', 'N/A')}")
            typer.echo("-" * 30)
    except Exception as e:
        typer.echo(f"获取存档列表失败: {e}")


@app.callback()
def main(
    style: Optional[str] = typer.Option(None, "--style", help="输出样式 (plain/rich)"),
    server: Optional[str] = typer.Option(None, "--server", help="服务器地址"),
):
    global _config
    if style:
        _config.style = style  # type: ignore
        _config_manager.save(_config)
        typer.echo(f"已设置输出样式为: {style}")
    if server:
        _config.server_url = server  # type: ignore
        _config_manager.save(_config)
        typer.echo(f"已设置服务器地址为: {server}")


if __name__ == "__main__":
    app()
