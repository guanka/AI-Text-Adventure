import { useState } from 'react'

interface Props {
  onStart: (username: string, job: string) => void
  onShowSessions: () => void
}

const JOBS = [
  { id: 'warrior', name: '战士', desc: '高生命值，物理攻击系' },
  { id: 'mage', name: '法师', desc: '高魔法值，奥术攻击系' },
  { id: 'priest', name: '牧师', desc: '治疗与buff，驱邪' },
  { id: 'summoner', name: '召唤师', desc: '召唤生物协助战斗' },
  { id: 'mechanic', name: '机械师', desc: '机械与陷阱，机关术' },
  { id: 'orc', name: '兽人战士', desc: '野蛮之力' },
  { id: 'necromancer', name: '亡灵法师', desc: '暗黑魔法' },
  { id: 'shadow_hunter', name: '暗影猎人', desc: '潜行与暗杀' },
]

export default function StartScreen({ onStart, onShowSessions }: Props) {
  const [username, setUsername] = useState('')
  const [job, setJob] = useState('warrior')

  return (
    <div className="start-screen">
      <div className="start-card">
        <h1>AI 文字冒险</h1>
        <p>选择你的职业，命运由你掌控</p>

        <article>
          <label>
            你的名字
            <input
              type="text"
              value={username}
              onChange={e => setUsername(e.target.value)}
              placeholder="输入名称..."
            />
          </label>
        </article>

        <article>
          <label>选择职业</label>
          <div className="job-grid">
            {JOBS.map(j => (
              <button
                key={j.id}
                onClick={() => setJob(j.id)}
                className={`job-btn ${job === j.id ? 'selected' : ''}`}
              >
                <strong>{j.name}</strong>
                <small>{j.desc}</small>
              </button>
            ))}
          </div>
        </article>

        <button
          onClick={() => username && onStart(username, job)}
          disabled={!username}
          className="start-btn"
        >
          开始冒险
        </button>

        <button
          onClick={onShowSessions}
          className="sessions-btn"
        >
          继续游戏
        </button>
      </div>
    </div>
  )
}
