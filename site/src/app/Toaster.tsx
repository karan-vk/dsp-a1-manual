import { Link } from 'react-router';
import { Check, X } from 'lucide-react';
import { dismissToast, useToasts } from '../lib/toast.ts';
import { cx } from '../lib/utils.ts';
import s from './Toaster.module.css';

/** Renders lib/toast toasts (mounted once by Root). */
export function Toaster() {
  const list = useToasts((st) => st.list);
  return (
    <div className={s.wrap} aria-live="polite" role="status" data-shell>
      {list.map((t) => (
        <div key={t.id} className={cx(s.toast, t.tone && s[t.tone])}>
          {t.tone === 'ok' && <Check size={16} aria-hidden="true" className={s.icon} />}
          <span className={s.text}>{t.text}</span>
          {t.action &&
            (t.action.to ? (
              <Link to={t.action.to} className={s.action} onClick={() => dismissToast(t.id)}>{t.action.label}</Link>
            ) : (
              <button type="button" className={s.action} onClick={() => { t.action?.run?.(); dismissToast(t.id); }}>{t.action.label}</button>
            ))}
          <button type="button" className={s.close} onClick={() => dismissToast(t.id)} aria-label="Dismiss">
            <X size={14} aria-hidden="true" />
          </button>
        </div>
      ))}
    </div>
  );
}
