import { create } from 'zustand'
import { startGame, makeChoice, GameResponse, GameStatus } from '../api/gameApi'

interface GameState extends GameResponse {}

interface GameStore {
  gameState: GameState | null
  isLoading: boolean
  error: string | null
  startGame: (username: string, job: string) => Promise<void>
  makeChoice: (choiceIndex: number) => Promise<void>
  sendCommand: (command: string) => Promise<void>
}

export const useGameStore = create<GameStore>((set, get) => ({
  gameState: null,
  isLoading: false,
  error: null,
  
  startGame: async (username: string, job: string) => {
    set({ isLoading: true, error: null })
    try {
      const response = await startGame(username, job)
      console.log('Game state:', response)
      console.log('Story type:', typeof response.story)
      console.log('Choices type:', typeof response.choices)
      set({ gameState: response, isLoading: false })
    } catch {
      set({ error: '启动游戏失败', isLoading: false })
    }
  },
  
  makeChoice: async (choiceIndex: number) => {
    const { gameState } = get()
    if (!gameState) return
    
    set({ isLoading: true, error: null })
    try {
      const response = await makeChoice(gameState.session_id, choiceIndex)
      set({ gameState: response, isLoading: false })
    } catch {
      set({ error: '选择失败', isLoading: false })
    }
  },
  
  sendCommand: async (command: string) => {
    const { gameState } = get()
    if (!gameState) return
    
    set({ isLoading: true, error: null })
    try {
      const response = await makeChoice(gameState.session_id, command as any)
      set({ gameState: response, isLoading: false })
    } catch {
      set({ error: '命令失败', isLoading: false })
    }
  }
}))
