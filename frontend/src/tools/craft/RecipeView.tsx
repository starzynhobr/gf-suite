// Receita completa do alvo ativo, no formato do jogo: [resultado] = [A] + [B] + [75× C],
// com cada ingrediente fabricável abrindo a sua própria linha logo abaixo.
import clsx from 'clsx'
import { ChevronRight, PackageCheck, PackageOpen, Shuffle } from 'lucide-react'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useItem } from '../../game/itemCache'
import { qualityVar } from '../../theme/theme'
import { EmptyState, SectionTitle } from '../../ui/controls'
import { ItemTile } from '../../ui/ItemTile'
import type { PlanResult, TreeNode } from './api'
import { useCraft } from './store'

export function RecipeView({ plan }: { plan: PlanResult | undefined }) {
  const { t } = useTranslation('craft')
  const active = useCraft((s) => s.active)
  const tree = plan?.trees.find((node) => node.item === active)
  const item = useItem(active)

  return (
    <section className="flex min-h-0 flex-1 flex-col gap-3 rounded-2xl border border-line bg-surface p-4" aria-labelledby="recipe-title">
      <SectionTitle
        aside={
          <span className="inline-flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-info" /> {t('recipe.legendCraft')}
          </span>
        }
      >
        <span id="recipe-title">{t('recipe.title')}</span>
        {item && (
          <span className="ml-2 text-xs font-normal" style={{ color: qualityVar(item.q) }}>
            {item.name} × {tree?.qty ?? 1}
          </span>
        )}
      </SectionTitle>
      <div className="min-h-0 flex-1 overflow-auto pr-1" role="tree" aria-labelledby="recipe-title">
        {tree ? (
          tree.children ? (
            <RecipeRow node={tree} depth={0} />
          ) : (
            <EmptyState title={t('recipe.noRecipe')} />
          )
        ) : (
          <EmptyState title={t('recipe.emptyTitle')}>{t('recipe.emptyBody')}</EmptyState>
        )}
      </div>
    </section>
  )
}

function RecipeRow({ node, depth }: { node: TreeNode; depth: number }) {
  const { t } = useTranslation('craft')
  const [open, setOpen] = useState(true)
  const { setChoice, toggleAsBase } = useCraft.getState()
  const craftableChildren = (node.children ?? []).filter((child) => child.children)
  return (
    <div role="treeitem" aria-expanded={craftableChildren.length ? open : undefined}>
      <div
        className={clsx('flex items-center gap-2.5 rounded-xl py-2 pr-2', depth === 0 ? 'bg-raised pl-2' : 'hover:bg-raised/60')}
        style={{ marginLeft: depth * 28 }}
      >
        <button
          type="button"
          aria-label={open ? t('recipe.collapse') : t('recipe.expand')}
          onClick={() => setOpen(!open)}
          className={clsx('flex size-5 items-center justify-center text-muted', !craftableChildren.length && 'invisible')}
        >
          <ChevronRight size={14} className={clsx('transition', open && 'rotate-90')} />
        </button>
        <ItemTile item={node.item} badge={node.qty} />
        <span aria-hidden="true" className="w-3 text-center text-lg text-muted">
          =
        </span>
        {(node.children ?? []).map((child, index) => (
          <span key={`${child.item}-${index}`} className="flex items-center gap-2.5">
            {index > 0 && (
              <span aria-hidden="true" className="text-muted">
                +
              </span>
            )}
            <ItemTile
              item={child.item}
              badge={child.qty}
              craftable={Boolean(child.children)}
              dimmed={child.as_base}
              onClick={child.as_base ? () => toggleAsBase(child.item) : undefined}
              title={child.as_base ? t('recipe.asBaseUndo') : undefined}
            />
          </span>
        ))}
        <div className="ml-auto flex items-center gap-1">
          {node.recipes > 1 && (
            <button
              type="button"
              onClick={() => setChoice(node.item, (node.choice + 1) % node.recipes)}
              className="inline-flex h-7 items-center gap-1 rounded-md border border-line px-2 text-[11px] text-text-2 hover:text-text"
              title={t('recipe.switch')}
            >
              <Shuffle size={12} /> {t('recipe.option', { index: node.choice + 1, total: node.recipes })}
            </button>
          )}
          {depth > 0 && (
            <button
              type="button"
              onClick={() => toggleAsBase(node.item)}
              className="flex size-7 items-center justify-center rounded-md text-muted hover:bg-raised hover:text-text"
              title={t('recipe.asBase')}
              aria-label={t('recipe.asBase')}
            >
              {node.as_base ? <PackageCheck size={14} /> : <PackageOpen size={14} />}
            </button>
          )}
        </div>
      </div>
      {open && craftableChildren.map((child, index) => <RecipeRow key={`${child.item}-${index}`} node={child} depth={depth + 1} />)}
    </div>
  )
}
