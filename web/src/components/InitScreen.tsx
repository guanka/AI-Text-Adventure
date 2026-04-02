import { useState, useEffect } from 'react'

interface Props {
  job: string
}

const INIT_MESSAGES = [
  '正在构建世界...',
  '正在绘制地图...',
  '正在初始化角色性格...',
  '正在唤醒古代神灵...',
  '正在给Boss化妆...',
  '正在隐藏彩蛋...',
  '正在酝酿阴谋...',
  '即将踏入冒险...',
]

export default function InitScreen({ job }: Props) {
  const [current, setCurrent] = useState(0)

  useEffect(() => {
    if (current >= INIT_MESSAGES.length) return
    const timer = setTimeout(() => setCurrent(c => c + 1), 1200 + Math.random() * 800)
    return () => clearTimeout(timer)
  }, [current])

  const message = INIT_MESSAGES[Math.min(current, INIT_MESSAGES.length - 1)]

  return (
    <div className="init-screen">
      <div className="init-card">
        <h1>AI 文字冒险</h1>
        <div className="init-message">
          <span className="loading-dots"><span></span><span></span><span></span></span>
          <span>{message}</span>
        </div>
        <p className="init-job">{job}</p>
      </div>
    </div>
  )
}
