import { FormEvent, useMemo, useState } from 'react';
import { ClipboardList } from 'lucide-react';
import type { Language, PredictionRequest } from '../types/api';
import { buildPayload, FieldValues, validateClientSide } from '../utils/validation';

type PredictionFormProps = {
  language: Language;
  isSubmitting: boolean;
  onSubmit: (payload: PredictionRequest) => Promise<void>;
  onClearResults: () => void;
};

type FieldDefinition = {
  name: string;
  labelVi: string;
  labelEn: string;
  type: 'number' | 'text' | 'select';
  placeholder?: string;
  required?: boolean;
  step?: string;
  options?: Array<{ value: string; vi: string; en: string }>;
};

type SectionDefinition = {
  titleVi: string;
  titleEn: string;
  descriptionVi: string;
  descriptionEn: string;
  fields: FieldDefinition[];
};

const sections: SectionDefinition[] = [
  {
    titleVi: 'Thông tin bắt buộc',
    titleEn: 'Core inputs',
    descriptionVi: 'Chỉ cần ba trường này để chạy dự đoán. Các trường khác giúp tăng chất lượng đầu vào.',
    descriptionEn: 'Only these three fields are required. Optional fields improve input quality.',
    fields: [
      { name: 'sleep_duration_hrs', labelVi: 'Thời lượng ngủ', labelEn: 'Sleep duration', type: 'number', step: '0.1', placeholder: '7.2', required: true },
      { name: 'exercise_day', labelVi: 'Có tập thể dục', labelEn: 'Exercise day', type: 'select', required: true, options: [
        { value: '', vi: 'Chọn', en: 'Select' },
        { value: '1', vi: 'Có', en: 'Yes' },
        { value: '0', vi: 'Không', en: 'No' },
      ] },
      { name: 'stress_score', labelVi: 'Mức stress', labelEn: 'Stress score', type: 'number', step: '0.1', placeholder: '4', required: true },
    ],
  },
  {
    titleVi: 'Giấc ngủ & lối sống',
    titleEn: 'Sleep & lifestyle',
    descriptionVi: 'Các trường tùy chọn mô tả thói quen trước khi ngủ và hoạt động trong ngày.',
    descriptionEn: 'Optional fields describing sleep habits and daily activity.',
    fields: [
      { name: 'sleep_latency_mins', labelVi: 'Thời gian vào giấc', labelEn: 'Sleep latency', type: 'number', step: '1', placeholder: '20' },
      { name: 'wake_episodes_per_night', labelVi: 'Số lần thức giấc', labelEn: 'Wake episodes', type: 'number', step: '1', placeholder: '1' },
      { name: 'caffeine_mg_before_bed', labelVi: 'Caffeine trước ngủ', labelEn: 'Caffeine before bed', type: 'number', step: '1', placeholder: '80' },
      { name: 'alcohol_units_before_bed', labelVi: 'Rượu/bia trước ngủ', labelEn: 'Alcohol before bed', type: 'number', step: '0.1', placeholder: '0' },
      { name: 'screen_time_before_bed_mins', labelVi: 'Thời gian màn hình', labelEn: 'Screen time before bed', type: 'number', step: '1', placeholder: '60' },
      { name: 'steps_that_day', labelVi: 'Số bước trong ngày', labelEn: 'Steps that day', type: 'number', step: '1', placeholder: '8000' },
      { name: 'nap_duration_mins', labelVi: 'Thời gian ngủ trưa', labelEn: 'Nap duration', type: 'number', step: '1', placeholder: '20' },
    ],
  },
  {
    titleVi: 'Công việc & trạng thái',
    titleEn: 'Work & condition',
    descriptionVi: 'Các trường liên quan đến lịch làm việc và trạng thái cá nhân.',
    descriptionEn: 'Work schedule and personal condition fields.',
    fields: [
      { name: 'work_hours_that_day', labelVi: 'Giờ làm việc', labelEn: 'Work hours', type: 'number', step: '0.5', placeholder: '8' },
      { name: 'shift_work', labelVi: 'Làm ca', labelEn: 'Shift work', type: 'select', options: [
        { value: '', vi: 'Không rõ', en: 'Unknown' },
        { value: '1', vi: 'Có', en: 'Yes' },
        { value: '0', vi: 'Không', en: 'No' },
      ] },
      { name: 'chronotype', labelVi: 'Nhịp sinh học', labelEn: 'Chronotype', type: 'select', options: [
        { value: '', vi: 'Không rõ', en: 'Unknown' },
        { value: 'Morning', vi: 'Sáng', en: 'Morning' },
        { value: 'Neutral', vi: 'Trung tính', en: 'Neutral' },
        { value: 'Evening', vi: 'Tối', en: 'Evening' },
      ] },
      { name: 'mental_health_condition', labelVi: 'Tình trạng tinh thần', labelEn: 'Mental health condition', type: 'select', options: [
        { value: '', vi: 'Không muốn nhập', en: 'Prefer not to say' },
        { value: 'Healthy', vi: 'Không ghi nhận', en: 'Healthy' },
        { value: 'Anxiety', vi: 'Lo âu', en: 'Anxiety' },
        { value: 'Depression', vi: 'Trầm cảm', en: 'Depression' },
        { value: 'Both', vi: 'Cả hai', en: 'Both' },
      ] },
    ],
  },
  {
    titleVi: 'Hồ sơ & môi trường',
    titleEn: 'Profile & environment',
    descriptionVi: 'Các trường bổ sung, có thể để trống nếu người dùng không biết hoặc không muốn nhập.',
    descriptionEn: 'Additional fields that can be left blank if unknown or not preferred.',
    fields: [
      { name: 'age', labelVi: 'Tuổi', labelEn: 'Age', type: 'number', step: '1', placeholder: '28' },
      { name: 'gender', labelVi: 'Giới tính', labelEn: 'Gender', type: 'select', options: [
        { value: '', vi: 'Không muốn nhập', en: 'Prefer not to say' },
        { value: 'Male', vi: 'Nam', en: 'Male' },
        { value: 'Female', vi: 'Nữ', en: 'Female' },
        { value: 'Other', vi: 'Khác', en: 'Other' },
      ] },
      { name: 'occupation', labelVi: 'Nghề nghiệp', labelEn: 'Occupation', type: 'text', placeholder: 'Software Engineer' },
      { name: 'bmi', labelVi: 'BMI', labelEn: 'BMI', type: 'number', step: '0.1', placeholder: '23.5' },
      { name: 'heart_rate_resting_bpm', labelVi: 'Nhịp tim nghỉ', labelEn: 'Resting heart rate', type: 'number', step: '1', placeholder: '68' },
      { name: 'sleep_aid_used', labelVi: 'Dùng hỗ trợ ngủ', labelEn: 'Sleep aid used', type: 'select', options: [
        { value: '', vi: 'Không rõ', en: 'Unknown' },
        { value: '1', vi: 'Có', en: 'Yes' },
        { value: '0', vi: 'Không', en: 'No' },
      ] },
      { name: 'room_temperature_celsius', labelVi: 'Nhiệt độ phòng', labelEn: 'Room temperature', type: 'number', step: '0.1', placeholder: '24' },
      { name: 'weekend_sleep_diff_hrs', labelVi: 'Lệch giờ ngủ cuối tuần', labelEn: 'Weekend sleep difference', type: 'number', step: '0.1', placeholder: '0.8' },
      { name: 'season', labelVi: 'Mùa', labelEn: 'Season', type: 'select', options: [
        { value: '', vi: 'Không rõ', en: 'Unknown' },
        { value: 'Spring', vi: 'Xuân', en: 'Spring' },
        { value: 'Summer', vi: 'Hè', en: 'Summer' },
        { value: 'Autumn', vi: 'Thu', en: 'Autumn' },
        { value: 'Winter', vi: 'Đông', en: 'Winter' },
      ] },
      { name: 'day_type', labelVi: 'Loại ngày', labelEn: 'Day type', type: 'select', options: [
        { value: '', vi: 'Không rõ', en: 'Unknown' },
        { value: 'Weekday', vi: 'Ngày thường', en: 'Weekday' },
        { value: 'Weekend', vi: 'Cuối tuần', en: 'Weekend' },
      ] },
    ],
  },
];

function initialValues(): FieldValues {
  return Object.fromEntries(
    sections.flatMap((section) => section.fields.map((field) => [field.name, ''])),
  );
}

export function PredictionForm({ language, isSubmitting, onSubmit, onClearResults }: PredictionFormProps) {
  const [values, setValues] = useState<FieldValues>(() => initialValues());
  const [errors, setErrors] = useState<Record<string, string>>({});
  const isVi = language === 'vi';

  const completedOptional = useMemo(() => {
    const optionalFields = sections.flatMap((section) => section.fields).filter((field) => !field.required);
    const filled = optionalFields.filter((field) => values[field.name]?.trim()).length;
    return { filled, total: optionalFields.length };
  }, [values]);

  function updateField(name: string, value: string) {
    setValues((current) => ({ ...current, [name]: value }));
    setErrors((current) => {
      const next = { ...current };
      delete next[name];
      return next;
    });
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const validation = validateClientSide(values);
    if (!validation.isValid) {
      setErrors(validation.errors);
      return;
    }

    await onSubmit(buildPayload(values));
  }

  function fillExample() {
    setValues({
      ...initialValues(),
      age: '28',
      gender: 'Male',
      occupation: 'Software Engineer',
      bmi: '23.5',
      sleep_duration_hrs: '6.8',
      sleep_latency_mins: '20',
      wake_episodes_per_night: '1',
      caffeine_mg_before_bed: '80',
      alcohol_units_before_bed: '0',
      screen_time_before_bed_mins: '60',
      exercise_day: '1',
      steps_that_day: '8000',
      nap_duration_mins: '20',
      stress_score: '5',
      work_hours_that_day: '8',
      chronotype: 'Morning',
      mental_health_condition: 'Healthy',
      heart_rate_resting_bpm: '68',
      sleep_aid_used: '0',
      shift_work: '0',
      room_temperature_celsius: '24',
      weekend_sleep_diff_hrs: '0.8',
      season: 'Summer',
      day_type: 'Weekday',
    });
    setErrors({});
  }

  function clearOptional() {
    setValues((current) => ({
      ...initialValues(),
      sleep_duration_hrs: current.sleep_duration_hrs,
      exercise_day: current.exercise_day,
      stress_score: current.stress_score,
    }));
    setErrors({});
  }

  function clearAll() {
    setValues(initialValues());
    setErrors({});
    onClearResults();
  }

  return (
    <section className="form-card" id="dashboard">
      <div className="card-heading row-between">
        <div>
          <span className="section-kicker">{isVi ? 'Nhập dữ liệu' : 'Input data'}</span>
          <h2>{isVi ? 'Dự đoán hiệu suất nhận thức' : 'Cognitive performance prediction'}</h2>
          <p>
            {isVi
              ? 'Ba trường bắt buộc là thời lượng ngủ, tập thể dục và mức stress. Các trường còn lại có thể bỏ trống.'
              : 'Required fields are sleep duration, exercise day, and stress score. Optional fields can be left blank.'}
          </p>
        </div>
        <ClipboardList size={22} />
      </div>

      <div className="form-toolbar">
        <span>
          {isVi ? 'Trường tùy chọn đã nhập' : 'Optional fields filled'}:{' '}
          <strong>{completedOptional.filled}/{completedOptional.total}</strong>
        </span>
        <div className="toolbar-actions">
          <button type="button" className="secondary-button" onClick={fillExample}>
            {isVi ? 'Dữ liệu mẫu' : 'Example'}
          </button>
          <button type="button" className="ghost-button" onClick={clearOptional}>
            {isVi ? 'Xóa tùy chọn' : 'Clear optional'}
          </button>
          <button type="button" className="ghost-button" onClick={clearAll}>
            {isVi ? 'Xóa tất cả' : 'Clear all'}
          </button>
        </div>
      </div>

      <form className="prediction-form" onSubmit={handleSubmit}>
        {sections.map((section) => (
          <fieldset className="form-section" key={section.titleEn}>
            <legend>{isVi ? section.titleVi : section.titleEn}</legend>
            <p>{isVi ? section.descriptionVi : section.descriptionEn}</p>
            <div className="field-grid">
              {section.fields.map((field) => (
                <label className="field-control" key={field.name}>
                  <span>
                    {isVi ? field.labelVi : field.labelEn}
                    {field.required && <em>{isVi ? ' bắt buộc' : ' required'}</em>}
                  </span>
                  {field.type === 'select' ? (
                    <select value={values[field.name]} onChange={(event) => updateField(field.name, event.target.value)}>
                      {field.options?.map((option) => (
                        <option value={option.value} key={`${field.name}-${option.value}`}>
                          {isVi ? option.vi : option.en}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input
                      type={field.type}
                      value={values[field.name]}
                      step={field.step}
                      placeholder={field.placeholder}
                      onChange={(event) => updateField(field.name, event.target.value)}
                    />
                  )}
                  {errors[field.name] && <small className="field-error">{errors[field.name]}</small>}
                </label>
              ))}
            </div>
          </fieldset>
        ))}

        <div className="form-actions">
          <button className="primary-button" type="submit" disabled={isSubmitting}>
            {isSubmitting ? (isVi ? 'Đang xử lý...' : 'Processing...') : (isVi ? 'Chạy dự đoán' : 'Run prediction')}
          </button>
        </div>
      </form>
    </section>
  );
}
