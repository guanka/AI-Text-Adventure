import { useState } from 'react'
import StatusBar from './components/StatusBar'
import StoryPanel from './components/StoryPanel'
import ChoicePanel from './components/ChoicePanel'
import StartScreen from './components/StartScreen'
import SessionList from './components/SessionList'
import { useGameStore } from './stores/gameStore'
import { GameResponse } from './api/gameApi'
import InventoryModal from './components/InventoryModal'
import GameOverModal from './components/GameOverModal'
import InitScreen from './components/InitScreen'

function App() {
  const { gameState, startGame, sendAction, isLoading, useItem, useSkill } = useGameStore()
  const [modalTab, setModalTab] = useState<'items' | 'skills' | null>(null)
  const [showSessions, setShowSessions] = useState(false)
  const [lastUsername, setLastUsername] = useState<string>('')
  const [lastJob, setLastJob] = useState<string>('warrior')
  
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
    if (isLoading) {
      return <InitScreen job={lastJob} />
    }
  return <StartScreen onStart={(username, job) => {
    setLastUsername(username)
    setLastJob(job)
    void startGame(username, job)
  }} onShowSessions={() => setShowSessions(true)} />
  }
  
  return (
    <div className="game-container">
      <StatusBar status={gameState.status} />
      <div className="game-main">
        {gameState.game_over ? (
        <GameOverModal
            reason={gameState.game_over as 'death' | 'madness' | 'victory'}
            story={gameState.story}
            onRestart={() => {
              void startGame(lastUsername || '冒险者', lastJob || 'warrior')
            }}
          />
        ) : (
          <> 
            {modalTab !== null && (
            <InventoryModal
                key={modalTab}
                defaultTab={modalTab ?? 'items'}
                isOpen={modalTab !== null}
                onClose={() => setModalTab(null)}
                inventory={gameState.inventory}
                skills={gameState.skills}
                status={gameState.status}
                onUseItem={useItem}
                onUseSkill={useSkill}
              />
            )}
            <StoryPanel story={gameState.story} playerAction={gameState.player_action} />
            <ChoicePanel 
              choices={gameState.choices} 
              onAction={sendAction}
              isLoading={isLoading}
              onOpenInventory={() => setModalTab('items')}
              onOpenSkills={() => setModalTab('skills')}
            />
          </>
        )}
      </div>
    </div>
  )
}

export default App
