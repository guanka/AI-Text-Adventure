interface Props {
  choices: string[]
  onChoice: (index: number) => void
}

export default function ChoicePanel({ choices, onChoice }: Props) {
  if (choices.length === 0) return null

  return (
    <div className="choice-panel">
      <h3>你的选择：</h3>
      <div className="choice-list">
        {choices.map((choice, i) => (
          <button
            key={i}
            onClick={() => onChoice(i)}
            className="choice-btn"
          >
            {i + 1}. {choice}
          </button>
        ))}
      </div>
    </div>
  )
}
