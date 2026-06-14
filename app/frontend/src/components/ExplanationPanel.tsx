import { ArrowDownRight, ArrowUpRight, FlaskConical } from 'lucide-react';
import type { ExplanationResponse, FactorContribution, Language } from '../types/api';
import { formatContribution } from '../utils/formatters';

type ExplanationPanelProps = {
  language: Language;
  explanation: ExplanationResponse | null;
  isLoading: boolean;
};

function ContributionList({
  items,
  type,
  emptyText,
}: {
  items: FactorContribution[];
  type: 'positive' | 'negative';
  emptyText: string;
}) {
  if (items.length === 0) {
    return <p className="muted small-text">{emptyText}</p>;
  }

  return (
    <ul className="contribution-list">
      {items.map((item) => (
        <li key={`${type}-${item.feature}-${item.contribution}`}>
          <span className="factor-name">{item.display_name}</span>
          <span className={type === 'positive' ? 'contribution positive' : 'contribution negative'}>
            {formatContribution(item.contribution)} pts
          </span>
        </li>
      ))}
    </ul>
  );
}

export function ExplanationPanel({ language, explanation, isLoading }: ExplanationPanelProps) {
  const isVi = language === 'vi';

  return (
    <section className="explanation-card">
      <div className="card-heading row-between">
        <div>
          <span className="section-kicker">XAI</span>
          <h2>{isVi ? 'Yếu tố ảnh hưởng chính' : 'Primary influence factors'}</h2>
        </div>
        <FlaskConical size={20} />
      </div>

      {isLoading && <p className="muted">{isVi ? 'Đang giải thích dự đoán...' : 'Explaining prediction...'}</p>}

      {!isLoading && !explanation && (
        <p className="muted">
          {isVi
            ? 'Sau khi chạy dự đoán, hệ thống sẽ tự động gọi SHAP để giải thích kết quả.'
            : 'After prediction, the system automatically calls SHAP explanation.'}
        </p>
      )}

      {explanation && (
        <>
          <div className="factor-section">
            <div className="factor-title positive-title">
              <ArrowUpRight size={15} />
              <span>{isVi ? 'Yếu tố làm tăng dự đoán' : 'Factors increasing prediction'}</span>
            </div>
            <ContributionList
              items={explanation.top_positive_factors}
              type="positive"
              emptyText={isVi ? 'Không có yếu tố tăng nổi bật.' : 'No major increasing factors.'}
            />
          </div>

          <div className="factor-section">
            <div className="factor-title negative-title">
              <ArrowDownRight size={15} />
              <span>{isVi ? 'Yếu tố làm giảm dự đoán' : 'Factors decreasing prediction'}</span>
            </div>
            <ContributionList
              items={explanation.top_negative_factors}
              type="negative"
              emptyText={isVi ? 'Không có yếu tố giảm nổi bật.' : 'No major decreasing factors.'}
            />
          </div>

          <p className="explanation-note">
            {isVi
              ? 'Đóng góp đặc trưng chỉ giải thích cách mô hình đưa ra dự đoán này và không chứng minh quan hệ nhân quả.'
              : explanation.explanation_note}
          </p>
        </>
      )}
    </section>
  );
}
