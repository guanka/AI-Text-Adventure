import { useState } from 'react'

interface Props {
  choices: string[]
  onChoice: (index: number) => void
  onCommand: (command: string) => void
  isLoading?: boolean
}

export default function ChoicePanel({ choices, onChoice, onCommand, isLoading }: Props) {
  const [showInput, setShowInput] = useState(false)
  const [command, setCommand] = useState('')

  const handleSend = () => {
    const trimmed = command.trim()
    if (!trimmed) return
    onCommand(trimmed)
    setCommand('')
    setShowInput(false)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  if (choices.length === 0 && !showInput) return null

  if (isLoading) {
    return (
      <div className="choice-panel">
        <h3>你的选择：</h3>
        <div className="loading-indicator">
          <span className="loading-dots">
            <span></span>
            <span></span>
            <span></span>
          </span>
          <span className="loading-text">正在行动...</span>
        </div>
      </div>
    )
  }

  return (
    <div className="choice-panel">
      <h3>你的选择：</h3>
      <div className="choice-list">
        {choices.map((choice, i) => (
          <button
            key={i}
            onClick={() => onChoice(i)}
            className="choice-btn"
            disabled={isLoading}
          >
            {i + 1}. {choice}
          </button>
        ))}
      </div>
      <div className="free-action-area">
        {!showInput ? (
          <button
            className="free-action-btn"
            onClick={() => setShowInput(true)}
            disabled={isLoading}
          >
            自由行动
          </button>
        ) : (
          <div className="free-action-input">
            <textarea
              value={command}
              onChange={e => setCommand(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="输入你想做的事情..."
              autoFocus
              rows={2}
            />
            <div className="free-action-buttons">
              <button
                className="free-action-cancel"
                onClick={() => { setShowInput(false); setCommand('') }}
              >
                取消
              </button>
              <button
                className="free-action-send"
                onClick={handleSend}
                disabled={!command.trim() || isLoading}
              >
                行动
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
