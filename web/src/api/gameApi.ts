const API_BASE = ''

export interface GameStatus {
  hp: number
  max_hp: number
  mp: number
  max_mp: number
  level: number
  job: string
  exp: number
  sanity?: number      // already in backend but may be optional
  max_sanity?: number
  sanity_effect?: string
  chapter_round?: number
  chapter_round_max?: number
  current_chapter?: number
}

export interface InventoryItem {
  item_id: string
  name: string
  description: string
  item_type: string
  quantity: number
}

export interface Skill {
  skill_id: string
  name: string
  description: string
  mp_cost: number
  cooldown_rounds: number
  current_cooldown: number
}

export interface GameResponse {
  session_id: string
  story: string
  player_action: string
  choices: string[]
  status: GameStatus
  inventory: InventoryItem[]
  skills: Skill[]
  game_over?: 'death' | 'madness' | 'victory'
  is_victory?: boolean
  is_death?: boolean
  is_madness?: boolean
}

export async function startGame(username: string, job: string): Promise<GameResponse> {
  const res = await fetch(`${API_BASE}/api/game/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, job })
  })
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`)
  }
  return res.json()
}

export async function sendAction(sessionId: string, command: string): Promise<GameResponse> {
  const res = await fetch(`${API_BASE}/api/game/action`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, command })
  })
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`)
  }
  return res.json()
}

export interface SaveInfo {
  session_id: string
  username: string
  job: string
  save_time: string
  chapter?: string
}

export async function listSaves(): Promise<SaveInfo[]> {
  const res = await fetch(`${API_BASE}/api/game/saves`)
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`)
  }
  return res.json()
}

export async function loadSave(sessionId: string): Promise<GameResponse> {
  const res = await fetch(`${API_BASE}/api/game/save/${sessionId}`)
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`)
  }
  return res.json()
}
