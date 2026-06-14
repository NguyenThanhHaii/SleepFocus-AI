import { useEffect, useMemo, useState } from 'react';
import { DisclaimerBox } from './components/DisclaimerBox';
import { ErrorAlert } from './components/ErrorAlert';
import { ExplanationPanel } from './components/ExplanationPanel';
import { Header } from './components/Header';
import { InputGuidePanel } from './components/InputGuidePanel';
import { ModelStatusCard } from './components/ModelStatusCard';
import { PredictionForm } from './components/PredictionForm';
import { PredictionResult } from './components/PredictionResult';
import { ProjectInfoPanels } from './components/ProjectInfoPanels';
import { ResultGuidePanel } from './components/ResultGuidePanel';
import { NavigationSection, Sidebar } from './components/Sidebar';
import { explain, getHealth, getModelInfo, predict } from './api/sleepFocusApi';
import type {
  ApiErrorResponse,
  ExplanationResponse,
  HealthResponse,
  Language,
  ModelInfoResponse,
  PredictionRequest,
  PredictionResponse,
} from './types/api';

function extractApiError(error: unknown, language: Language): { title: string; message: string; details: string[] } {
  const fallback = language === 'vi'
    ? { title: 'Không thể xử lý yêu cầu', message: 'Vui lòng kiểm tra backend hoặc dữ liệu đầu vào.', details: [] }
    : { title: 'Request failed', message: 'Please check the backend service or input data.', details: [] };

  if (!(error instanceof Error)) return fallback;

  const payload = (error as Error & { payload?: ApiErrorResponse | null }).payload;
  const details = payload?.error?.details?.map((item) => `${item.field}: ${item.issue}`) ?? [];

  return {
    title: payload?.error?.code ?? fallback.title,
    message: payload?.error?.message ?? error.message ?? fallback.message,
    details,
  };
}

function App() {
  const [language, setLanguage] = useState<Language>(() => {
    const stored = localStorage.getItem('sleepfocus-language');
    return stored === 'en' ? 'en' : 'vi';
  });
  const [activeSection, setActiveSection] = useState<NavigationSection>('prediction');
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfoResponse | null>(null);
  const [statusLoading, setStatusLoading] = useState(true);
  const [statusError, setStatusError] = useState<string | null>(null);
  const [prediction, setPrediction] = useState<PredictionResponse | null>(null);
  const [explanation, setExplanation] = useState<ExplanationResponse | null>(null);
  const [isPredicting, setIsPredicting] = useState(false);
  const [isExplaining, setIsExplaining] = useState(false);
  const [apiError, setApiError] = useState<{ title: string; message: string; details: string[] } | null>(null);

  const copy = useMemo(() => ({
    title: language === 'vi' ? 'Dự đoán hiệu suất nhận thức' : 'Cognitive performance prediction',
    subtitle: language === 'vi'
      ? 'Nguyên mẫu nghiên cứu dùng dữ liệu giấc ngủ và lối sống để ước lượng điểm hiệu suất nhận thức.'
      : 'Research prototype estimating cognitive performance from sleep and lifestyle inputs.',
    backendUnavailable: language === 'vi'
      ? 'Không kết nối được backend. Hãy chạy FastAPI server ở cổng 8000.'
      : 'Cannot connect to backend. Start the FastAPI server on port 8000.',
  }), [language]);

  useEffect(() => {
    localStorage.setItem('sleepfocus-language', language);
  }, [language]);

  useEffect(() => {
    async function loadStatus() {
      setStatusLoading(true);
      setStatusError(null);
      try {
        const [healthResponse, infoResponse] = await Promise.all([getHealth(), getModelInfo()]);
        setHealth(healthResponse);
        setModelInfo(infoResponse);
      } catch {
        setStatusError(copy.backendUnavailable);
      } finally {
        setStatusLoading(false);
      }
    }

    loadStatus();
  }, [copy.backendUnavailable]);

  function navigateTo(section: NavigationSection) {
    setActiveSection(section);
    const node = document.getElementById(section);
    node?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function clearResults() {
    setPrediction(null);
    setExplanation(null);
    setApiError(null);
  }

  async function handlePrediction(payload: PredictionRequest) {
    setIsPredicting(true);
    setIsExplaining(false);
    setPrediction(null);
    setExplanation(null);
    setApiError(null);

    try {
      const predictionResponse = await predict(payload);
      setPrediction(predictionResponse);
      setIsPredicting(false);
      setIsExplaining(true);

      try {
        const explanationResponse = await explain(payload);
        setExplanation(explanationResponse);
      } catch (error) {
        setApiError(extractApiError(error, language));
      } finally {
        setIsExplaining(false);
      }
    } catch (error) {
      setApiError(extractApiError(error, language));
      setIsPredicting(false);
      setIsExplaining(false);
    }
  }

  return (
    <div className="app-shell">
      <Sidebar language={language} activeSection={activeSection} onNavigate={navigateTo} />
      <div className="app-main">
        <Header language={language} onLanguageChange={setLanguage} />

        <main className="dashboard-layout">
          <section className="intro-panel" id="prediction">
            <div>
              <span className="section-kicker">SleepFocus-AI</span>
              <h2>{copy.title}</h2>
              <p>{copy.subtitle}</p>
            </div>
            <ModelStatusCard
              language={language}
              health={health}
              modelInfo={modelInfo}
              isLoading={statusLoading}
              error={statusError}
            />
          </section>

          {apiError && (
            <ErrorAlert title={apiError.title} message={apiError.message} details={apiError.details} />
          )}

          <div className="workspace-grid">
            <PredictionForm
              language={language}
              isSubmitting={isPredicting || isExplaining}
              onSubmit={handlePrediction}
              onClearResults={clearResults}
            />
            <aside className="result-column">
              <PredictionResult language={language} prediction={prediction} isLoading={isPredicting} />
              <ExplanationPanel language={language} explanation={explanation} isLoading={isExplaining} />
              <DisclaimerBox language={language} />
            </aside>
          </div>

          <InputGuidePanel language={language} />
          <ResultGuidePanel language={language} />
          <ProjectInfoPanels language={language} modelInfo={modelInfo} />
        </main>
      </div>
    </div>
  );
}

export default App;
