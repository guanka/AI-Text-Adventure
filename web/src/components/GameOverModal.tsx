

type Props = {
  reason: 'death' | 'madness' | 'victory'
  story: string
  onRestart: () => void
}

const TITLE_MAP: Record<string, string> = {
  death: '你已死亡',
  madness: '你已陷入疯狂',
  victory: '恭喜通关',
}

export default function GameOverModal({ reason, story, onRestart }: Props) {
  const title = TITLE_MAP[reason] ?? '游戏结束'

  return (
    <div className="game-over-overlay" role="dialog" aria-label="游戏结束">
      <div className="game-over-modal">
        <h2 className="game-over-title">{title}</h2>
        <div className="game-over-story">{story}</div>
        <button className="game-over-restart-btn" onClick={onRestart}>
          重新开始
        </button>
      </div>
    </div>
  )
}
