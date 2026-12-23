/** "Leave feedback": a header button that opens a short form. The message reaches the admin page, with the tab the
 * user was on and the language they were learning. */
import { MessageSquarePlus } from 'lucide-react'
import { useState } from 'react'
import { api } from '../lib/api'
import { useAction, useApp } from '../lib/context'
import { t } from '../lib/i18n'
import { Modal } from './common'

export default function Feedback({ page, wide }: { page: string; wide?: boolean }) {
  const { lang, toast } = useApp()
  const [open, setOpen] = useState(false)
  const [text, setText] = useState('')
  const [sending, run] = useAction()

  const send = () => {
    if (!text.trim()) return toast(t('Write your message first'))
    run(async () => {
      await api.feedback.send({ text, page, lang })
      setText('')
      setOpen(false)
      toast(t('Thank you! Your feedback was sent.'))
    })
  }

  return (
    <>
      {wide ? (
        <button className="g wide" onClick={() => setOpen(true)}>
          <MessageSquarePlus className="i" aria-hidden />
          {t('Leave feedback')}
        </button>
      ) : (
        <button
          className="g small icon feedback-btn"
          onClick={() => setOpen(true)}
          aria-label={t('Leave feedback')}
          title={t('Leave feedback')}
        >
          <MessageSquarePlus size={17} aria-hidden />
        </button>
      )}
      <Modal open={open} onClose={() => setOpen(false)}>
        <div className="box feedback-form">
          <b>{t('Leave feedback')}</b>
          <p className="mu">{t('A bug, an idea, something you love or hate: tell us, we read everything.')}</p>
          <textarea
            rows={5}
            value={text}
            maxLength={4000}
            autoFocus
            placeholder={t('Your message…')}
            aria-label={t('Your message…')}
            onChange={(e) => setText(e.target.value)}
          />
          <button className="wide" onClick={send} disabled={sending}>
            {t(sending ? 'Sending…' : 'Send')}
          </button>
        </div>
      </Modal>
    </>
  )
}
