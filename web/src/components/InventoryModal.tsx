import { useEffect, useState } from 'react'
import { InventoryItem, Skill, GameStatus } from '../api/gameApi'

type Props = {
  isOpen: boolean
  onClose: () => void
  inventory: InventoryItem[]
  skills: Skill[]
  status: GameStatus
  onUseItem: (item: InventoryItem) => void
  onUseSkill: (skill: Skill) => void
  defaultTab?: 'items' | 'skills'
}

export default function InventoryModal({
  isOpen,
  onClose,
  inventory,
  skills,
  status,
  onUseItem,
  onUseSkill
  , defaultTab
}: Props) {
  const [tab, setTab] = useState<'items' | 'skills'>(defaultTab ?? 'items')

  // Reset tab when modal opens
  useEffect(() => {
    if (isOpen) {
      setTab(defaultTab ?? 'items')
    }
  }, [isOpen, defaultTab])

  if (!isOpen) return null

  return (
    <div className="modal-overlay" onClick={onClose} aria-label="Inventory Modal Overlay">
      <section className="modal-container" onClick={e => e.stopPropagation()} aria-label="Inventory and Skills">
        <div className="modal-header">
          <h3>背包与技能</h3>
          <button className="modal-close-btn" aria-label="Close" onClick={onClose}>×</button>
        </div>
        <div className="modal-tabs" role="tablist" aria-label="选项">
          <button
            className={`modal-tab-btn ${tab === 'items' ? 'active' : ''}`}
            role="tab"
            aria-selected={tab === 'items'}
            onClick={() => setTab('items')}
          >
            物品
          </button>
          <button
            className={`modal-tab-btn ${tab === 'skills' ? 'active' : ''}`}
            role="tab"
            aria-selected={tab === 'skills'}
            onClick={() => setTab('skills')}
          >
            技能
          </button>
        </div>
        <div className="modal-body" role="tabpanel" aria-label={tab === 'items' ? '物品列表' : '技能列表'}>
          {tab === 'items' ? (
            inventory && inventory.length > 0 ? (
              inventory.map(item => (
                <div className="inventory-item" key={item.item_id}>
                  <div className="item-info">
                    <div className="item-name">{item.name}<span className="item-qty">x{item.quantity}</span></div>
                    <div className="item-desc">{item.description}</div>
                  </div>
                  <button className="item-use-btn" onClick={() => onUseItem(item)}>使用</button>
                </div>
              ))
            ) : (
              <div className="modal-empty">背包空空如也</div>
            )
          ) : (
            (skills && skills.length > 0) ? (
              skills.map(skill => {
                const isCooldown = skill.current_cooldown > 0
                const lacksMp = status.mp < skill.mp_cost
                const disabled = isCooldown || lacksMp
                return (
                  <div className={`skill-item ${disabled ? 'disabled' : ''}`} key={skill.skill_id}>
                    <div className="skill-info">
                      <div className="skill-name">{skill.name}</div>
                      <div className="skill-desc">{skill.description}</div>
                      <div className="skill-meta">
                        <span className="skill-cost">MP: {skill.mp_cost}</span>
                        {skill.current_cooldown > 0 && (
                          <span className="skill-cooldown" style={{ marginLeft: 8 }}>
                            冷却中({skill.current_cooldown}回合)
                          </span>
                        )}
                        {status.mp < skill.mp_cost && (
                          <span className="skill-cost" style={{ marginLeft: 8 }}>MP不足</span>
                        )}
                      </div>
                    </div>
                    <button className="skill-use-btn" disabled={disabled} onClick={() => onUseSkill(skill)}>
                      使用
                    </button>
                  </div>
                )
              })
            ) : (
              <div className="modal-empty">未习得技能</div>
            )
          )}
        </div>
      </section>
    </div>
  )
}
