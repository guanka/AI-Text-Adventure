interface Props {
  story: string
  playerAction?: string
}

export default function StoryPanel({ story, playerAction }: Props) {
  return (
    <div className="story-panel">
      {playerAction && <p className="player-action">▸ {playerAction}</p>}
      {story}
    </div>
  )
}
