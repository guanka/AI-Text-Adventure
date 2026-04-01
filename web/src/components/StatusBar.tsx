import { GameStatus } from '../api/gameApi'

interface Props {
  status: GameStatus
}

export default function StatusBar({ status }: Props) {
  const hpPercent = (status.hp / status.max_hp) * 100
  const hasMp = typeof status.max_mp === 'number' && status.max_mp > 0
  const mpPercent = hasMp ? (status.mp / status.max_mp) * 100 : 0

  return (
    <div className="status-bar">
      <article>
        <span>{status.job}</span>
      </article>
      <article>
        <span>HP</span>
        <div className="hp-bar">
          <div className="hp-fill" style={{ width: `${hpPercent}%` }}></div>
        </div>
        <span>{status.hp}/{status.max_hp}</span>
      </article>
      {hasMp && (
        <article>
          <span>MP</span>
          <div className="mp-bar">
            <div className="mp-fill" style={{ width: `${mpPercent}%` }}></div>
          </div>
          <span>{status.mp}/{status.max_mp}</span>
        </article>
      )}
    </div>
  )
}
