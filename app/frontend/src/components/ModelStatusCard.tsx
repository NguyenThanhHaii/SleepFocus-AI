import { CheckCircle2, Server, XCircle } from "lucide-react";
import type { HealthResponse, Language, ModelInfoResponse } from "../types/api";
import { formatMetric, formatR2 } from "../utils/formatters";

type ModelStatusCardProps = {
  language: Language;
  health: HealthResponse | null;
  modelInfo: ModelInfoResponse | null;
  isLoading: boolean;
  error: string | null;
};

function humanize(value?: string | null) {
  if (!value) return "—";
  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

export function ModelStatusCard({
  language,
  health,
  modelInfo,
  isLoading,
  error,
}: ModelStatusCardProps) {
  const isVi = language === "vi";
  const online = health?.status === "ok" && health.model_loaded;

  return (
    <section
      className="model-status-card compact-card"
      aria-label={isVi ? "Trạng thái mô hình" : "Model status"}
    >
      <div className="model-status-header">
        <div>
          <span className="section-kicker">
            {isVi ? "Trạng thái mô hình" : "Model status"}
          </span>
          <h2>
            {online
              ? isVi
                ? "Sẵn sàng"
                : "Ready"
              : isVi
                ? "Chưa sẵn sàng"
                : "Unavailable"}
          </h2>
        </div>
        <div
          className={
            online ? "status-indicator online" : "status-indicator offline"
          }
        >
          {online ? <CheckCircle2 size={16} /> : <XCircle size={16} />}
        </div>
      </div>

      {isLoading && (
        <p className="muted compact-copy">
          {isVi ? "Đang kiểm tra backend..." : "Checking backend..."}
        </p>
      )}

      {error && (
        <div className="inline-warning compact-copy">
          <Server size={15} />
          <span>{error}</span>
        </div>
      )}

      {modelInfo && (
        <div className="model-status-content">
          <div className="model-meta-list">
            <div className="model-meta-row">
              <span>{isVi ? "Vai trò" : "Role"}</span>
              <strong>{humanize(modelInfo.model_role)}</strong>
            </div>
            <div className="model-meta-row">
              <span>{isVi ? "Kịch bản" : "Scenario"}</span>
              <strong>{humanize(modelInfo.scenario)}</strong>
            </div>
          </div>

          {/* <div className="status-metric-row" aria-label={isVi ? 'Chỉ số kiểm thử' : 'Test metrics'}>
            <div className="status-metric-item">
              <span>MAE</span>
              <strong>{formatMetric(modelInfo.metrics.test_mae)}</strong>
            </div>
            <div className="status-metric-item">
              <span>RMSE</span>
              <strong>{formatMetric(modelInfo.metrics.test_rmse)}</strong>
            </div>
            <div className="status-metric-item">
              <span>R²</span>
              <strong>{formatR2(modelInfo.metrics.test_r2)}</strong>
            </div>
          </div> */}
        </div>
      )}
    </section>
  );
}
