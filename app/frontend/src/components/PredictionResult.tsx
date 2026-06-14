import { GaugeCircle } from 'lucide-react';
import type { Language, PredictionResponse } from '../types/api';
import { bandLabel, formatScore, qualityLabel } from '../utils/formatters';

type PredictionResultProps = {
  language: Language;
  prediction: PredictionResponse | null;
  isLoading: boolean;
};

export function PredictionResult({ language, prediction, isLoading }: PredictionResultProps) {
  const isVi = language === 'vi';

  if (!prediction && !isLoading) {
    return (
      <section className="result-card empty-state">
        <GaugeCircle size={28} />
        <h2>{isVi ? 'Chưa có kết quả' : 'No prediction yet'}</h2>
        <p>
          {isVi
            ? 'Nhập các trường bắt buộc và chạy dự đoán để xem điểm, sai số và khoảng điểm tham khảo.'
            : 'Enter required fields and run prediction to view score, error estimate, and score range.'}
        </p>
      </section>
    );
  }

  if (isLoading) {
    return (
      <section className="result-card loading-state">
        <span className="loader" />
        <p>{isVi ? 'Đang gọi mô hình...' : 'Calling model...'}</p>
      </section>
    );
  }

  if (!prediction) return null;

  const qualityClass = `quality-badge ${prediction.input_quality}`;

  return (
    <section className="result-card">
      <div className="card-heading row-between">
        <div>
          <span className="section-kicker">{isVi ? 'Kết quả suy luận' : 'Inference result'}</span>
          <h2>{isVi ? 'Dự đoán hiệu suất nhận thức' : 'Cognitive performance estimate'}</h2>
        </div>
        <span className={qualityClass}>
          {isVi ? 'Đầu vào' : 'Input'}: {qualityLabel(prediction.input_quality, language)}
        </span>
      </div>

      <div className="score-block">
        <span>{isVi ? 'Điểm ước lượng' : 'Estimated score'}</span>
        <strong>{formatScore(prediction.predicted_cognitive_performance_score)}</strong>
        <small>/ 100</small>
      </div>

      <div className="band-row">
        <span className={`band-pill ${prediction.performance_band}`}>
          {bandLabel(prediction.performance_band, language)}
        </span>
      </div>

      <div className="range-panel">
        <div>
          <span>{isVi ? 'Sai số điển hình' : 'Typical model error'}</span>
          <strong>±{formatScore(prediction.estimated_error_mae)} pts</strong>
        </div>
        <div>
          <span>{isVi ? 'Khoảng điểm tham khảo' : 'Estimated score range'}</span>
          <strong>
            {formatScore(prediction.estimated_score_range.lower)} – {formatScore(prediction.estimated_score_range.upper)}
          </strong>
        </div>
      </div>

      <p className="uncertainty-note">
        {isVi
          ? 'Khoảng điểm dựa trên sai số trung bình của mô hình trên tập test, không phải khoảng tin cậy được đảm bảo.'
          : prediction.uncertainty_note}
      </p>

      {prediction.warnings.length > 0 && (
        <div className="warning-list">
          <strong>{isVi ? 'Cảnh báo' : 'Warnings'}</strong>
          {prediction.warnings.map((warning) => (
            <p key={warning}>{warning}</p>
          ))}
        </div>
      )}

      {prediction.missing_input_count > 0 && (
        <details className="missing-details">
          <summary>
            {isVi
              ? `${prediction.missing_input_count} trường tùy chọn bị thiếu`
              : `${prediction.missing_input_count} optional fields missing`}
          </summary>
          <p>{prediction.missing_inputs.join(', ')}</p>
        </details>
      )}
    </section>
  );
}
