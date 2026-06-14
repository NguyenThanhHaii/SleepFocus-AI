import { Activity, Languages } from 'lucide-react';
import type { Language } from '../types/api';

type HeaderProps = {
  language: Language;
  onLanguageChange: (language: Language) => void;
};

export function Header({ language, onLanguageChange }: HeaderProps) {
  const isVi = language === 'vi';

  return (
    <header className="topbar">
      <div className="brand-lockup">
        <div className="brand-icon" aria-hidden="true">
          <Activity size={20} />
        </div>
        <div>
          <p className="eyebrow">SleepFocus-AI</p>
          <h1>{isVi ? 'Bảng điều khiển nghiên cứu' : 'Research Dashboard'}</h1>
        </div>
      </div>

      <div className="topbar-actions">
        <span className="system-pill">{isVi ? 'Nguyên mẫu nghiên cứu' : 'Research prototype'}</span>
        <button
          className="language-toggle"
          type="button"
          onClick={() => onLanguageChange(isVi ? 'en' : 'vi')}
          aria-label="Toggle language"
        >
          <Languages size={16} />
          {isVi ? 'EN' : 'VI'}
        </button>
      </div>
    </header>
  );
}
