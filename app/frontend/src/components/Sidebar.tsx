import { BarChart3, BookOpen, Brain, FlaskConical, HelpCircle, LineChart, ShieldCheck } from 'lucide-react';
import type { Language } from '../types/api';

export type NavigationSection = 'prediction' | 'guide' | 'results-guide' | 'model-info' | 'methodology' | 'limitations' | 'api-docs';

type SidebarProps = {
  language: Language;
  activeSection: NavigationSection;
  onNavigate: (section: NavigationSection) => void;
};

export function Sidebar({ language, activeSection, onNavigate }: SidebarProps) {
  const items: Array<{ id: NavigationSection; vi: string; en: string; icon: typeof Brain }> = [
    { id: 'prediction', vi: 'Dự đoán', en: 'Prediction', icon: Brain },
    { id: 'guide', vi: 'Hướng dẫn nhập liệu', en: 'Input guide', icon: HelpCircle },
    { id: 'results-guide', vi: 'Diễn giải kết quả', en: 'Result guide', icon: LineChart },
    { id: 'model-info', vi: 'Thông tin mô hình', en: 'Model info', icon: BarChart3 },
    { id: 'methodology', vi: 'Phương pháp', en: 'Methodology', icon: FlaskConical },
    { id: 'limitations', vi: 'Giới hạn & đạo đức', en: 'Limitations & ethics', icon: ShieldCheck },
    { id: 'api-docs', vi: 'Tài liệu API', en: 'API docs', icon: BookOpen },
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="logo-mark">SF</div>
        <div>
          <strong>SleepFocus-AI</strong>
          <span>{language === 'vi' ? 'Nguyên mẫu nghiên cứu' : 'Research prototype'}</span>
        </div>
      </div>

      <nav className="sidebar-nav" aria-label="Main navigation">
        {items.map(({ id, vi, en, icon: Icon }) => (
          <button
            className={activeSection === id ? 'nav-item active' : 'nav-item'}
            type="button"
            onClick={() => onNavigate(id)}
            key={id}
          >
            <Icon size={16} />
            <span>{language === 'vi' ? vi : en}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-note">
        <ShieldCheck size={15} />
        <span>
          {language === 'vi'
            ? 'Kết quả chỉ dùng cho nghiên cứu giáo dục, không phải chẩn đoán y khoa.'
            : 'For educational research only, not medical diagnosis.'}
        </span>
      </div>
    </aside>
  );
}
