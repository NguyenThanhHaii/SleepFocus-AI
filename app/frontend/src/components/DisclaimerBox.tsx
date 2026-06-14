import { ShieldCheck } from 'lucide-react';
import type { Language } from '../types/api';

export function DisclaimerBox({ language }: { language: Language }) {
  return (
    <section className="disclaimer-box">
      <ShieldCheck size={18} />
      <p>
        {language === 'vi'
          ? 'SleepFocus-AI là nguyên mẫu nghiên cứu giáo dục. Kết quả không dùng cho chẩn đoán y khoa, quyết định lâm sàng hoặc thay thế chuyên gia y tế.'
          : 'SleepFocus-AI is an educational research prototype. Results are not intended for medical diagnosis, clinical decision-making, or replacing healthcare professionals.'}
      </p>
    </section>
  );
}
