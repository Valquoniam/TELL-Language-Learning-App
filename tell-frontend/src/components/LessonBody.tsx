import { Fragment } from 'react'
import type { LessonBlock } from '../lib/types'

/** Text with **bold** words. */
export function Rich({ text }: { text: string }) {
  const parts = text.split(/\*\*(.+?)\*\*/g)
  return <>{parts.map((p, i) => (i % 2 ? <b key={i}>{p}</b> : <Fragment key={i}>{p}</Fragment>))}</>
}

export function Body({ blocks }: { blocks: LessonBlock[] }) {
  return (
    <div className="lesson-body">
      {blocks.map((b, i) =>
        b.type === 'p' ? (
          <p key={i}>
            <Rich text={b.text} />
          </p>
        ) : b.type === 'list' ? (
          <ul key={i}>
            {b.items.map((it, j) => (
              <li key={j}>
                <Rich text={it} />
              </li>
            ))}
          </ul>
        ) : (
          <div key={i} className="ltable-wrap">
            <table className="ltable">
              <thead>
                <tr>
                  {b.rows[0].map((c, j) => (
                    <th key={j}>
                      <Rich text={c} />
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {b.rows.slice(1).map((r, j) => (
                  <tr key={j}>
                    {r.map((c, k) => (
                      <td key={k}>
                        <Rich text={c} />
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ),
      )}
    </div>
  )
}
