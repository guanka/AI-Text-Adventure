interface Props {
  story: string
}

export default function StoryPanel({ story }: Props) {
  return (
    <div className="story-panel">
      {story}
    </div>
  )
}
