import { LineChart } from 'lucide-react';
import type { Language } from '../types/api';

type ResultGuidePanelProps = {
  language: Language;
};

export function ResultGuidePanel({ language }: ResultGuidePanelProps) {
  const isVi = language === 'vi';

  const interpretation = isVi
    ? [
        ['Điểm dự đoán', 'Là điểm mô hình ước lượng, không phải điểm đo trực tiếp.'],
        ['Sai số điển hình', 'Dựa trên MAE của mô hình deployable trên tập test. Đây là sai số tham khảo, không phải đảm bảo.'],
        ['Khoảng điểm tham khảo', 'Được tính bằng điểm dự đoán ± sai số điển hình. Không gọi là khoảng tin cậy 95%.'],
        ['Yếu tố ảnh hưởng', 'SHAP cho biết feature nào làm dự đoán tăng hoặc giảm trong riêng bản ghi này. Không chứng minh quan hệ nhân quả.'],
      ]
    : [
        ['Predicted score', 'The model estimate, not a directly measured cognitive performance score.'],
        ['Typical error', 'Based on the deployable model MAE on the test set. It is a reference error, not a guarantee.'],
        ['Estimated range', 'Calculated as prediction ± typical error. It is not a 95% confidence interval.'],
        ['Influence factors', 'SHAP shows which features increase or decrease this prediction. It does not prove causality.'],
      ];

  const suggestions = isVi
    ? [
        'Giữ lịch ngủ đều hơn và hạn chế thay đổi giờ ngủ cuối tuần quá lớn.',
        'Giảm caffeine, rượu/bia và thời gian màn hình sát giờ ngủ nếu các yếu tố này đang kéo điểm xuống.',
        'Theo dõi stress và cân nhắc nghỉ ngơi, vận động nhẹ hoặc kỹ thuật thư giãn.',
        'Nếu tình trạng mất ngủ, mệt mỏi hoặc lo âu kéo dài, nên trao đổi với chuyên gia y tế. Ứng dụng này không thay thế tư vấn chuyên môn.',
      ]
    : [
        'Keep a more consistent sleep schedule and avoid large weekend sleep shifts.',
        'Reduce caffeine, alcohol, and screen time close to bedtime if they decrease the prediction.',
        'Monitor stress and consider rest, light activity, or relaxation techniques.',
        'If sleep problems, fatigue, or anxiety persist, consult a qualified professional. This app does not replace professional advice.',
      ];

  return (
    <section className="info-panel" id="results-guide">
      <div className="card-heading row-between">
        <div>
          <span className="section-kicker">{isVi ? 'Diễn giải' : 'Interpretation'}</span>
          <h2>{isVi ? 'Hiểu kết quả và hướng cải thiện' : 'Understanding results and next steps'}</h2>
          <p>
            {isVi
              ? 'Phần này giúp đọc kết quả một cách thận trọng, tránh xem điểm dự đoán là kết luận chắc chắn.'
              : 'This section helps interpret results carefully and avoid treating the prediction as a definitive conclusion.'}
          </p>
        </div>
        <LineChart size={20} />
      </div>

      <div className="guide-table compact-guide">
        {interpretation.map(([title, description]) => (
          <div className="guide-row" key={title}>
            <span>{title}</span>
            <p>{description}</p>
          </div>
        ))}
      </div>

      <div className="recommendation-box">
        <h3>{isVi ? 'Gợi ý hành động mang tính tham khảo' : 'Reference suggestions'}</h3>
        <ul>
          {suggestions.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </div>
    </section>
  );
}
