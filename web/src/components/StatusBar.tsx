import { GameStatus } from '../api/gameApi'

interface Props {
  status: GameStatus
}

export default function StatusBar({ status }: Props) {
  const hpPercent = (status.hp / status.max_hp) * 100

  return (
    <div className="status-bar">
      <article>
        <span>{status.job}</span>
        <span> Lv.{status.level}</span>
      </article>
      <article>
        <span>HP</span>
        <div className="hp-bar">
          <div className="hp-fill" style={{ width: `${hpPercent}%` }}></div>
        </div>
        <span>{status.hp}/{status.max_hp}</span>
      </article>
    </div>
  )
}
