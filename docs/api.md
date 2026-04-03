# AI Game API 接口文档

Base URL: `http://localhost:8000`

---

## 公共数据模型

### InventoryItem

```json
{
  "item_id": "herb",
  "name": "草药",
  "description": "",
  "item_type": "consumable",
  "quantity": 3
}
```

### Skill

```json
{
  "skill_id": "fireball",
  "name": "火球术",
  "description": "发射一颗火球",
  "mp_cost": 30,
  "cooldown_rounds": 3,
  "current_cooldown": 0
}
```

### GameStatusPublic

```json
{
  "hp": 100, "max_hp": 100,
  "mp": 50, "max_mp": 50,
  "level": 1, "job": "warrior", "exp": 0,
  "sanity": 100, "max_sanity": 100, "sanity_effect": "绝对理智",
  "chapter_round": 5, "chapter_round_max": 40, "current_chapter": 1
}
```

### GameResponse

所有游戏相关接口的统一响应格式。

```json
{
  "session_id": "abc123",
  "story": "你来到了一个陌生的地方...",
  "player_action": "调查房间",
  "choices": ["打开门", "检查窗户", "离开"],
  "inventory": [],
  "skills": [],
  "status": {},
  "game_over": null,
  "is_victory": false,
  "is_death": false,
  "is_madness": false
}
```

---

## 接口列表

### `GET /`

服务状态检查。

**响应:**

```json
{ "message": "AI Game API", "version": "0.1.0" }
```

---

### `POST /api/game/start`

开始新游戏。随机生成章节主题、初始化技能。

**请求体:**

```json
{ "username": "冒险者", "job": "warrior" }
```

`job` 可选值: `warrior` | `mage` | `priest` | `summoner` | `mechanic` | `orc` | `necromancer` | `shadow_hunter`

**响应:** `GameResponse`

---

### `POST /api/game/action`

提交玩家行动（选择选项或自由输入）。

**请求体:**

```json
{ "session_id": "abc123", "command": "调查房间" }
```

`command` 说明：
- 选项文字或自由行动指令
- 使用物品: `"使用草药"` / `"用药水"`
- 使用技能: `"使用火球术"`（仅限 MP 足够且冷却结束的技能）

**响应:** `GameResponse`

**特殊返回（技能/物品失败时 story 中直接返回提示）:**
- MP不足: story 为 `"MP不足，无法使用火球术"`, choices 为 `["继续"]`
- 冷却中: story 为 `"火球术还在冷却中（剩余2回合）"`, choices 为 `["继续"]`

---

### `GET /api/game/status/{session_id}`

查询当前游戏状态。

**响应:** `GameResponse`（`player_action` 为空）

**错误:** `404` — Session 不存在

---

### `GET /api/game/saves`

列出所有存档。

**响应:** `array`

```json
[
  { "session_id": "abc123", "username": "冒险者", "job": "warrior", "save_time": "2026-04-02 10:00:00" }
]
```

---

### `GET /api/game/save/{session_id}`

加载存档到内存并返回游戏状态。

**响应:** `GameResponse`

**错误:** `404` — 存档不存在

---

### `POST /api/game/save`

手动保存当前游戏进度。

**请求体:**

```json
{ "session_id": "abc123", "save_name": "第一章完成" }
```

`save_name` 可选。

**响应:**

```json
{ "path": "saves/abc123.json", "session_id": "abc123", "save_time": "2026-04-02 10:00:00", "save_name": "第一章完成" }
```

**错误:** `404` — Session 不在内存中

---

### `DELETE /api/game/save/{session_id}`

删除存档文件。

**响应:**

```json
{ "deleted": true, "session_id": "abc123" }
```

**错误:** `404` — 存档不存在

---

### `POST /api/llm/init`

手动初始化 LLM 客户端。

**响应:**

```json
{ "status": "success", "message": "LLM initialized" }
```

或

```json
{ "status": "error", "message": "API_KEY is not set" }
```

---

## 错误码

| 状态码 | 说明 |
|--------|------|
| `404` | Session/存档不存在 |
| `422` | 请求参数校验失败（缺少必填字段） |
| `500` | LLM 调用失败等内部错误 |
