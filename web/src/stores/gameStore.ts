import { create } from 'zustand'
import { startGame, sendAction, GameResponse } from '../api/gameApi'

interface GameState extends GameResponse {}

interface GameStore {
  gameState: GameState | null
  isLoading: boolean
  error: string | null
  startGame: (username: string, job: string) => Promise<void>
  sendAction: (command: string) => Promise<void>
}

export const useGameStore = create<GameStore>((set, get) => ({
  gameState: null,
  isLoading: false,
  error: null,
  
  startGame: async (username: string, job: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await startGame(username, job)
      set({ gameState: response, isLoading: false })
    } catch {
      set({ error: '启动游戏失败', isLoading: false })
    }
  },
  
  sendAction: async (command: string) => {
    const { gameState } = get()
    if (!gameState) return
    
    set({ isLoading: true, error: null })
    try {
      const response = await sendAction(gameState.session_id, command)
      set({ gameState: response, isLoading: false })
    } catch {
      set({ error: '行动失败', isLoading: false })
    }
  }
}))
