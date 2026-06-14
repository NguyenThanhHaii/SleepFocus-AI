import { HelpCircle } from 'lucide-react';
import type { Language } from '../types/api';

type InputGuidePanelProps = {
  language: Language;
};

export function InputGuidePanel({ language }: InputGuidePanelProps) {
  const isVi = language === 'vi';

  const rows = isVi
    ? [
        ['Thời lượng ngủ', 'Số giờ ngủ trong đêm gần nhất. Ví dụ: 6.8 hoặc 7.2.'],
        ['Có tập thể dục', 'Chọn Có nếu có vận động/tập luyện trong ngày.'],
        ['Mức stress', 'Tự đánh giá từ 0 đến 10; 0 là rất thấp, 10 là rất cao.'],
        ['Trường tùy chọn', 'Có thể bỏ trống nếu không biết. Hệ thống sẽ tự điền bằng thống kê học từ tập huấn luyện.'],
        ['Chất lượng đầu vào', 'Càng nhập nhiều trường tùy chọn, input_quality càng cao và kết quả tham khảo đáng tin cậy hơn.'],
      ]
    : [
        ['Sleep duration', 'Hours slept during the latest sleep period. Example: 6.8 or 7.2.'],
        ['Exercise day', 'Select Yes if there was exercise or meaningful activity during the day.'],
        ['Stress score', 'Self-rated score from 0 to 10; 0 is very low and 10 is very high.'],
        ['Optional fields', 'Can be left blank if unknown. The pipeline imputes missing values from training statistics.'],
        ['Input quality', 'More optional inputs usually produce higher input quality and a more reliable reference result.'],
      ];

  return (
    <section className="info-panel" id="guide">
      <div className="card-heading row-between">
        <div>
          <span className="section-kicker">{isVi ? 'Hướng dẫn' : 'Guide'}</span>
          <h2>{isVi ? 'Cách nhập dữ liệu' : 'How to enter inputs'}</h2>
          <p>
            {isVi
              ? 'Chỉ có ba trường bắt buộc. Những trường còn lại giúp mô hình hiểu ngữ cảnh tốt hơn nhưng không ép nhập.'
              : 'Only three fields are required. Other fields improve context but are not mandatory.'}
          </p>
        </div>
        <HelpCircle size={20} />
      </div>

      <div className="guide-table">
        {rows.map(([title, description]) => (
          <div className="guide-row" key={title}>
            <span>{title}</span>
            <p>{description}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
