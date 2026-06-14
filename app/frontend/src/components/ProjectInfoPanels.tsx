import { BookOpen, FlaskConical, ShieldCheck } from 'lucide-react';
import type { Language, ModelInfoResponse } from '../types/api';
import { formatMetric, formatR2 } from '../utils/formatters';

type ProjectInfoPanelsProps = {
  language: Language;
  modelInfo: ModelInfoResponse | null;
};

export function ProjectInfoPanels({ language, modelInfo }: ProjectInfoPanelsProps) {
  const isVi = language === 'vi';

  return (
    <>
      <section className="info-panel" id="model-info">
        <div className="card-heading row-between">
          <div>
            <span className="section-kicker">{isVi ? 'Mô hình' : 'Model'}</span>
            <h2>{isVi ? 'Thông tin mô hình triển khai' : 'Deployable model information'}</h2>
            <p>
              {isVi
                ? 'Frontend mặc định dùng model prototype_candidate / deployable_feature, không dùng mô hình research benchmark.'
                : 'The frontend uses the prototype_candidate / deployable_feature model by default, not the research benchmark.'}
            </p>
          </div>
          <BookOpen size={20} />
        </div>
        {modelInfo ? (
          <div className="model-info-grid">
            <div><span>{isVi ? 'Vai trò' : 'Role'}</span><strong>{modelInfo.model_role}</strong></div>
            <div><span>Scenario</span><strong>{modelInfo.scenario}</strong></div>
            <div><span>MAE</span><strong>{formatMetric(modelInfo.metrics.test_mae)}</strong></div>
            <div><span>RMSE</span><strong>{formatMetric(modelInfo.metrics.test_rmse)}</strong></div>
            <div><span>R²</span><strong>{formatR2(modelInfo.metrics.test_r2)}</strong></div>
          </div>
        ) : (
          <p className="muted">{isVi ? 'Chưa tải được thông tin mô hình.' : 'Model information is not available yet.'}</p>
        )}
      </section>

      <section className="info-panel" id="methodology">
        <div className="card-heading row-between">
          <div>
            <span className="section-kicker">{isVi ? 'Phương pháp' : 'Methodology'}</span>
            <h2>{isVi ? 'Luồng dự đoán' : 'Prediction workflow'}</h2>
            <p>
              {isVi
                ? 'Dữ liệu đầu vào được validate, tiền xử lý bằng pipeline đã fit từ Stage 3, sau đó đưa vào mô hình deployable từ Stage 4.'
                : 'Input data is validated, transformed by the Stage 3 preprocessing pipeline, then passed to the Stage 4 deployable model.'}
            </p>
          </div>
          <FlaskConical size={20} />
        </div>
        <ol className="method-list">
          <li>{isVi ? 'Người dùng nhập ba trường bắt buộc và các trường tùy chọn.' : 'The user enters three required fields and optional fields.'}</li>
          <li>{isVi ? 'Backend kiểm tra dữ liệu, điền thiếu bằng imputer từ pipeline.' : 'The backend validates data and imputes missing values using the preprocessing pipeline.'}</li>
          <li>{isVi ? 'Mô hình dự đoán điểm hiệu suất nhận thức và trả sai số tham khảo.' : 'The model predicts cognitive performance and returns a reference error estimate.'}</li>
          <li>{isVi ? 'SHAP giải thích các yếu tố làm tăng hoặc giảm dự đoán.' : 'SHAP explains which factors increase or decrease the prediction.'}</li>
        </ol>
      </section>

      <section className="info-panel" id="limitations">
        <div className="card-heading row-between">
          <div>
            <span className="section-kicker">{isVi ? 'Giới hạn' : 'Limitations'}</span>
            <h2>{isVi ? 'Giới hạn & đạo đức' : 'Limitations and ethics'}</h2>
            <p>
              {isVi
                ? 'Ứng dụng là nguyên mẫu nghiên cứu giáo dục, không dùng cho chẩn đoán hoặc quyết định y khoa.'
                : 'This is an educational research prototype and must not be used for diagnosis or medical decision-making.'}
            </p>
          </div>
          <ShieldCheck size={20} />
        </div>
        <ul className="method-list unordered">
          <li>{isVi ? 'Dữ liệu huấn luyện là dữ liệu synthetic.' : 'The training data is synthetic.'}</li>
          <li>{isVi ? 'Kết quả là dự đoán có sai số, không phải phép đo trực tiếp.' : 'The result is an error-prone prediction, not a direct measurement.'}</li>
          <li>{isVi ? 'Các yếu tố SHAP không chứng minh quan hệ nhân quả.' : 'SHAP factors do not prove causal effects.'}</li>
          <li>{isVi ? 'Không thay thế bác sĩ, chuyên gia giấc ngủ hoặc chuyên gia sức khỏe tinh thần.' : 'It does not replace clinicians, sleep specialists, or mental health professionals.'}</li>
        </ul>
      </section>

      <section className="info-panel" id="api-docs">
        <div className="card-heading row-between">
          <div>
            <span className="section-kicker">API</span>
            <h2>{isVi ? 'Tài liệu API' : 'API documentation'}</h2>
            <p>
              {isVi
                ? 'Khi backend đang chạy, có thể mở Swagger UI để xem và thử các endpoint.'
                : 'When the backend is running, open Swagger UI to view and test endpoints.'}
            </p>
          </div>
          <BookOpen size={20} />
        </div>
        <div className="api-link-row">
          <a href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer">http://127.0.0.1:8000/docs</a>
          <code>GET /health</code>
          <code>GET /model-info</code>
          <code>POST /predict</code>
          <code>POST /explain</code>
        </div>
      </section>
    </>
  );
}
