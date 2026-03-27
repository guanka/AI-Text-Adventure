import { useState, useEffect } from 'react'
import { listSaves, loadSave, SaveInfo, GameResponse } from '../api/gameApi'

interface Props {
  onBack: () => void
  onLoadSession: (response: GameResponse) => void
}

export default function SessionList({ onBack, onLoadSession }: Props) {
  const [saves, setSaves] = useState<SaveInfo[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    loadSaves()
  }, [])

  async function loadSaves() {
    try {
      setLoading(true)
      setError(null)
      const data = await listSaves()
      setSaves(data)
    } catch (e) {
      setError('加载存档列表失败')
    } finally {
      setLoading(false)
    }
  }

  async function handleLoad(sessionId: string) {
    try {
      setLoading(true)
      const response = await loadSave(sessionId)
      onLoadSession(response)
    } catch {
      setError('加载存档失败')
      setLoading(false)
    }
  }

  function formatTime(timeStr: string): string {
    try {
      const date = new Date(timeStr)
      return date.toLocaleString()
    } catch {
      return timeStr
    }
  }

  return (
    <div className="session-list">
      <div className="session-header">
        <button onClick={onBack} className="back-btn">← 返回</button>
        <h2>选择存档</h2>
      </div>

      {loading && <p>加载中...</p>}
      {error && <p className="error">{error}</p>}

      {!loading && saves.length === 0 && (
        <p>没有保存的游戏</p>
      )}

      {!loading && saves.length > 0 && (
        <div className="save-grid">
          {saves.map(save => (
            <button
              key={save.session_id}
              onClick={() => handleLoad(save.session_id)}
              className="save-card"
            >
              <div className="save-session">{save.session_id}</div>
              <div className="save-info">
                <span>{save.username}</span>
                <span>{save.job}</span>
              </div>
              <div className="save-time">{formatTime(save.save_time)}</div>
            </button>
          ))}
        </div>
      )}

      <style>{`
        .session-list {
          height: 100vh;
          background: #f5e6c8;
          padding: 4%;
        }
        .session-header {
          display: flex;
          align-items: center;
          gap: 4%;
          margin-bottom: 4%;
        }
        .back-btn {
          padding: 2% 4%;
          background: #92400e;
          color: #fef3c7;
          border: none;
          border-radius: 2%;
          cursor: pointer;
        }
        .session-header h2 {
          margin: 0;
          color: #92400e;
        }
        .error {
          color: #dc2626;
        }
        .save-grid {
          display: flex;
          flex-direction: column;
          gap: 2%;
        }
        .save-card {
          display: flex;
          flex-direction: column;
          gap: 1%;
          padding: 4%;
          background: #fef3c7;
          border: 0.1rem solid #92400e;
          border-radius: 2%;
          cursor: pointer;
          text-align: left;
          transition: background 0.2s;
        }
        .save-card:hover {
          background: #fde68a;
        }
        .save-session {
          font-family: monospace;
          font-size: 0.8rem;
          color: #78350f;
        }
        .save-info {
          display: flex;
          gap: 4%;
          font-size: 0.9rem;
          color: #451a03;
        }
        .save-time {
          font-size: 0.75rem;
          color: #92400e;
        }
      `}</style>
    </div>
  )
}
