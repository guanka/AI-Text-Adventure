const API_BASE = ''

export interface GameStatus {
  hp: number
  max_hp: number
  level: number
  job: string
}

export interface GameResponse {
  session_id: string
  story: string
  player_action: string
  choices: string[]
  status: GameStatus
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
