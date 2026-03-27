import { useState } from 'react'
import StatusBar from './components/StatusBar'
import StoryPanel from './components/StoryPanel'
import ChoicePanel from './components/ChoicePanel'
import StartScreen from './components/StartScreen'
import SessionList from './components/SessionList'
import { useGameStore } from './stores/gameStore'
import { GameResponse } from './api/gameApi'

function App() {
  const { gameState, startGame, makeChoice, sendCommand, isLoading } = useGameStore()
  const [showSessions, setShowSessions] = useState(false)
  
  if (showSessions) {
    return (
      <SessionList 
        onBack={() => setShowSessions(false)} 
        onLoadSession={(response: GameResponse) => {
          useGameStore.setState({ gameState: response })
          setShowSessions(false)
        }}
      />
    )
  }
  
  if (!gameState) {
    return <StartScreen onStart={startGame} onShowSessions={() => setShowSessions(true)} />
  }
  
  return (
    <div className="game-container">
      <StatusBar status={gameState.status} />
      <div className="game-main">
        <StoryPanel story={gameState.story} />
        <ChoicePanel 
          choices={gameState.choices} 
          onChoice={makeChoice}
          onCommand={sendCommand}
          isLoading={isLoading}
        />
      </div>
    </div>
  )
}

export default App
