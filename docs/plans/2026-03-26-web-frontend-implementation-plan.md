# React Web 前端实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal:** 创建 React Web 前端，实现与 FastAPI 后端通信的文字冒险游戏界面

**Architecture:** React + Vite + TypeScript，单页应用，通过 httpx 调用 FastAPI 后端

**Tech Stack:** React 18, Vite, TypeScript, Tailwind CSS, Zustand

---

## Task 1: 创建 React 项目结构

**Files:**
- Create: `src/App.tsx`
- Create: `src/main.tsx`
- Create: `src/index.css`
- Create: `src/api/gameApi.ts`
- Create: `src/stores/gameStore.ts`
- Create: `src/components/StoryPanel.tsx`
- Create: `src/components/ChoicePanel.tsx`
- Create: `src/components/StatusBar.tsx`
- Create: `src/components/StartScreen.tsx`

**Step 1: 创建项目基础文件**

```tsx
// src/main.tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

```tsx
// src/App.tsx
import { useState } from 'react'
import StoryPanel from './components/StoryPanel'
import ChoicePanel from './components/ChoicePanel'
import StatusBar from './components/StatusBar'
import StartScreen from './components/StartScreen'
import { useGameStore } from './stores/gameStore'

function App() {
  const { gameState, startGame, makeChoice } = useGameStore()
  
  if (!gameState) {
    return <StartScreen onStart={startGame} />
  }
  
  return (
    <div className="min-h-screen bg-amber-100 paper-texture">
      <StatusBar status={gameState.status} />
      <main className="container mx-auto px-4 py-8 max-w-3xl">
        <StoryPanel story={gameState.story} />
        <ChoicePanel 
          choices={gameState.choices} 
          onChoice={makeChoice}
        />
      </main>
    </div>
  )
}

export default App
```

```css
/* src/index.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

.paper-texture {
  background-color: #f5e6c8;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='100' height='100' viewBox='0 0 100 100'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100' height='100' filter='url(%23noise)' opacity='0.08'/%3E%3C/svg%3E");
}
```

```ts
// src/api/gameApi.ts
const API_BASE = 'http://localhost:8000'

export interface GameStatus {
  hp: number
  max_hp: number
  level: number
  job: string
}

export interface GameResponse {
  session_id: string
  story: string
  choices: string[]
  status: GameStatus
}

export async function startGame(username: string, job: string): Promise<GameResponse> {
  const res = await fetch(`${API_BASE}/api/game/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, job })
  })
  return res.json()
}

export async function makeChoice(sessionId: string, choiceIndex: number): Promise<GameResponse> {
  const res = await fetch(`${API_BASE}/api/game/choice`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, choice_index: choiceIndex })
  })
  return res.json()
}

export async function sendCommand(sessionId: string, command: string): Promise<GameResponse> {
  const res = await fetch(`${API_BASE}/api/game/command`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, command })
  })
  return res.json()
}
```

```ts
// src/stores/gameStore.ts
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
      set({ gameState: response, isLoading: false })
    } catch (e) {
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
    } catch (e) {
      set({ error: '选择失败', isLoading: false })
    }
  },
  
  sendCommand: async (command: string) => {
    const { gameState } = get()
    if (!gameState) return
    
    set({ isLoading: true, error: null })
    try {
      const response = await makeChoice(gameState.session_id, command)
      set({ gameState: response, isLoading: false })
    } catch (e) {
      set({ error: '命令失败', isLoading: false })
    }
  }
}))
```

**Step 2: 创建组件**

```tsx
// src/components/StoryPanel.tsx
interface Props {
  story: string
}

export default function StoryPanel({ story }: Props) {
  return (
    <div className="mb-8 p-6 bg-amber-50 border-4 border-amber-800 rounded-lg shadow-lg">
      <p className="text-amber-900 leading-relaxed text-lg font-serif whitespace-pre-wrap">
        {story}
      </p>
    </div>
  )
}
```

```tsx
// src/components/ChoicePanel.tsx
interface Props {
  choices: string[]
  onChoice: (index: number) => void
}

export default function ChoicePanel({ choices, onChoice }: Props) {
  if (choices.length === 0) return null
  
  return (
    <div className="space-y-3">
      <h3 className="text-amber-800 font-bold text-lg">你的选择：</h3>
      <div className="grid gap-3">
        {choices.map((choice, i) => (
          <button
            key={i}
            onClick={() => onChoice(i)}
            className="p-4 bg-amber-100 hover:bg-amber-200 border-2 border-amber-700 rounded-lg text-left transition-colors font-serif text-amber-900"
          >
            <span className="text-amber-700 font-bold mr-3">{i + 1}.</span>
            {choice}
          </button>
        ))}
      </div>
    </div>
  )
}
```

```tsx
// src/components/StatusBar.tsx
import { GameStatus } from '../api/gameApi'

interface Props {
  status: GameStatus
}

export default function StatusBar({ status }: Props) {
  return (
    <div className="bg-amber-800 text-amber-100 p-4 shadow-lg">
      <div className="container mx-auto max-w-3xl flex justify-between items-center">
        <div className="flex items-center gap-6">
          <span className="font-bold text-lg">{status.job}</span>
          <span>等级 {status.level}</span>
        </div>
        <div className="flex items-center gap-2">
          <span>HP</span>
          <div className="w-32 h-4 bg-amber-700 rounded-full overflow-hidden">
            <div 
              className="h-full bg-green-500 transition-all"
              style={{ width: `${(status.hp / status.max_hp) * 100}%` }}
            />
          </div>
          <span>{status.hp}/{status.max_hp}</span>
        </div>
      </div>
    </div>
  )
}
```

```tsx
// src/components/StartScreen.tsx
import { useState } from 'react'

interface Props {
  onStart: (username: string, job: string) => void
}

const JOBS = [
  { id: 'warrior', name: '战士', desc: '高生命值，物理攻击系' },
  { id: 'mage', name: '法师', desc: '高魔法值，奥术攻击系' },
  { id: 'priest', name: '牧师', desc: '治疗与buff，驱邪' },
  { id: 'summoner', name: '召唤师', desc: '召唤生物协助战斗' },
]

export default function StartScreen({ onStart }: Props) {
  const [username, setUsername] = useState('')
  const [job, setJob] = useState('warrior')
  
  return (
    <div className="min-h-screen bg-amber-100 paper-texture flex items-center justify-center p-8">
      <div className="bg-amber-50 border-4 border-amber-800 rounded-lg p-8 max-w-md w-full shadow-2xl">
        <h1 className="text-3xl font-bold text-amber-900 text-center mb-8 font-serif">
          AI 文字冒险
        </h1>
        
        <div className="space-y-6">
          <div>
            <label className="block text-amber-800 font-bold mb-2">你的名字</label>
            <input
              type="text"
              value={username}
              onChange={e => setUsername(e.target.value)}
              className="w-full p-3 border-2 border-amber-700 rounded-lg bg-amber-100 text-amber-900"
              placeholder="输入名称..."
            />
          </div>
          
          <div>
            <label className="block text-amber-800 font-bold mb-2">选择职业</label>
            <div className="grid grid-cols-2 gap-3">
              {JOBS.map(j => (
                <button
                  key={j.id}
                  onClick={() => setJob(j.id)}
                  className={`p-3 rounded-lg border-2 text-left transition-all ${
                    job === j.id 
                      ? 'border-amber-500 bg-amber-200' 
                      : 'border-amber-300 bg-amber-100 hover:bg-amber-200'
                  }`}
                >
                  <div className="font-bold text-amber-900">{j.name}</div>
                  <div className="text-sm text-amber-700">{j.desc}</div>
                </button>
              ))}
            </div>
          </div>
          
          <button
            onClick={() => username && onStart(username, job)}
            disabled={!username}
            className="w-full py-4 bg-amber-700 hover:bg-amber-600 disabled:bg-amber-300 text-amber-100 font-bold rounded-lg transition-colors text-xl"
          >
            开始冒险
          </button>
        </div>
      </div>
    </div>
  )
}
```

**Step 3: 创建 index.html 和配置文件**

```html
<!-- index.html -->
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <title>AI 文字冒险</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

```ts
// vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

```ts
// tsconfig.json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

```ts
// tsconfig.node.json
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
```

```bash
# package.json
{
  "name": "ai-game-web",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "zustand": "^4.5.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@vitejs/plugin-react": "^4.2.0",
    "autoprefixer": "^10.4.0",
    "postcss": "^8.4.0",
    "tailwindcss": "^3.4.0",
    "typescript": "^5.3.0",
    "vite": "^5.1.0"
  }
}
```

```js
// tailwind.config.js
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        amber: {
          50: '#fffbeb',
          100: '#fef3c7',
          200: '#fde68a',
          300: '#fcd34d',
          400: '#fbbf24',
          500: '#f59e0b',
          600: '#d97706',
          700: '#b45309',
          800: '#92400e',
          900: '#78350f',
        }
      },
      fontFamily: {
        serif: ['Georgia', 'serif'],
      }
    },
  },
  plugins: [],
}
```

```js
// postcss.config.js
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

**Step 4: 提交**

```bash
git add src/ index.html package.json vite.config.ts tsconfig.json tailwind.config.js postcss.config.js
git commit -m "feat(web): add React web frontend"
```

---

## Task 2: 测试 Web 前端

**Step 1: 安装依赖并启动**

```bash
cd web
npm install
npm run dev
```

**Step 2: 验证**
- 打开 http://localhost:3000
- 应该显示开始界面
- 输入名称、选择职业、点击开始冒险
- 应该能看到故事叙述和选项

---

## 总结

完成以上 2 个 Task 后，Web 前端将具备：
- 羊皮纸风格界面
- 开始界面（选择职业）
- 故事叙述显示
- 选项按钮
- 角色状态栏
