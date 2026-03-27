from abc import ABC, abstractmethod
from client.cli.api_client import GameStatus

class Renderer(ABC):
    @abstractmethod
    def story(self, text: str):
        pass
    
    @abstractmethod
    def choices(self, choices: list[str]):
        pass
    
    @abstractmethod
    def status(self, status: GameStatus):
        pass
    
    @abstractmethod
    def combat(self, event: dict):
        pass
    
    @abstractmethod
    def error(self, message: str):
        pass

class PlainRenderer(Renderer):
    def story(self, text: str):
        print(f"\n{text}\n")
    
    def choices(self, choices: list[str]):
        print("\n可选行动:")
        for i, choice in enumerate(choices, 1):
            print(f"  [{i}] {choice}")
    
    def status(self, status: GameStatus):
        print(f"\n状态: {status.job} | HP: {status.hp}/{status.max_hp} | 等级: {status.level}\n")
    
    def combat(self, event: dict):
        print(f"\n战斗: {event.get('message', '')}\n")
    
    def error(self, message: str):
        print(f"\n错误: {message}\n")

class RichRenderer(Renderer):
    def story(self, text: str):
        print(f"\n\033[33m{text}\033[0m\n")
    
    def choices(self, choices: list[str]):
        print("\n可选行动:")
        for i, choice in enumerate(choices, 1):
            print(f"  [\033[36m{i}\033[0m] {choice}")
    
    def status(self, status: GameStatus):
        print(f"\n状态: \033[32m{status.job}\033[0m | HP: {status.hp}/{status.max_hp} | 等级: {status.level}\n")
    
    def combat(self, event: dict):
        print(f"\n战斗: {event.get('message', '')}\n")
    
    def error(self, message: str):
        print(f"\n\033[31m错误: {message}\033[0m\n")
