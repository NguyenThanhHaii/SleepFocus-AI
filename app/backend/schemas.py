"""Pydantic schemas for SleepFocus-AI API requests and responses."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.backend.validation import blank_to_none, normalize_binary, normalize_choice

Gender = Literal["Male", "Female", "Other"]
Occupation = Literal[
    "Doctor",
    "Driver",
    "Freelancer",
    "Homemaker",
    "Lawyer",
    "Manager",
    "Nurse",
    "Retired",
    "Sales",
    "Software Engineer",
    "Student",
    "Teacher",
]
Chronotype = Literal["Morning", "Neutral", "Evening"]
MentalHealthCondition = Literal["Healthy", "Anxiety", "Depression", "Both"]
Season = Literal["Spring", "Summer", "Autumn", "Winter"]
DayType = Literal["Weekday", "Weekend"]
PerformanceBand = Literal["low", "moderate", "good", "high"]
InputQuality = Literal["high", "medium", "low"]
ContributionDirection = Literal["increases_prediction", "decreases_prediction"]


class PredictionRequest(BaseModel):
    """Input schema for one deployable SleepFocus-AI prediction.

    Only core fields are required. Optional fields can be omitted; the trained
    preprocessing pipeline imputes missing values using training-set statistics.
    """

    model_config = ConfigDict(extra="forbid", protected_namespaces=())

    age: int | None = Field(default=None, ge=18, le=90)
    gender: Gender | None = None
    occupation: Occupation | None = None
    bmi: float | None = Field(default=None, ge=10, le=60)

    sleep_duration_hrs: float = Field(..., ge=0, le=14)
    sleep_latency_mins: float | None = Field(default=None, ge=0, le=240)
    wake_episodes_per_night: int | None = Field(default=None, ge=0, le=20)

    caffeine_mg_before_bed: float | None = Field(default=None, ge=0, le=1000)
    alcohol_units_before_bed: float | None = Field(default=None, ge=0, le=20)
    screen_time_before_bed_mins: float | None = Field(default=None, ge=0, le=600)
    exercise_day: Literal[0, 1]
    steps_that_day: int | None = Field(default=None, ge=0, le=60000)
    nap_duration_mins: float | None = Field(default=None, ge=0, le=300)

    stress_score: float = Field(..., ge=0, le=10)
    work_hours_that_day: float | None = Field(default=None, ge=0, le=24)
    chronotype: Chronotype | None = None
    mental_health_condition: MentalHealthCondition | None = None

    heart_rate_resting_bpm: int | None = Field(default=None, ge=35, le=130)
    sleep_aid_used: Literal[0, 1] | None = None
    shift_work: Literal[0, 1] | None = None
    room_temperature_celsius: float | None = Field(default=None, ge=5, le=40)
    weekend_sleep_diff_hrs: float | None = Field(default=None, ge=-6, le=6)
    season: Season | None = None
    day_type: DayType | None = None

    @field_validator(
        "gender",
        "occupation",
        "chronotype",
        "mental_health_condition",
        "season",
        "day_type",
        mode="before",
    )
    @classmethod
    def normalize_text_choices(cls, value, info):
        return normalize_choice(info.field_name, value)

    @field_validator("exercise_day", "sleep_aid_used", "shift_work", mode="before")
    @classmethod
    def normalize_binary_fields(cls, value):
        return normalize_binary(value)

    @field_validator("age", "bmi", mode="before")
    @classmethod
    def normalize_optional_scalars(cls, value):
        return blank_to_none(value)


class ScoreRange(BaseModel):
    lower: float
    upper: float


class FactorContribution(BaseModel):
    feature: str
    display_name: str
    contribution: float
    direction: ContributionDirection


class PredictionResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    prediction_id: str
    predicted_cognitive_performance_score: float
    performance_band: PerformanceBand
    estimated_error_mae: float
    estimated_score_range: ScoreRange
    uncertainty_note: str
    model_role: str
    scenario: str
    model_family: str
    input_feature_count: int
    missing_input_count: int
    missing_inputs: list[str]
    input_quality: InputQuality
    warnings: list[str]
    disclaimer: str


class ExplanationResponse(PredictionResponse):
    explanation_method: str
    top_positive_factors: list[FactorContribution]
    top_negative_factors: list[FactorContribution]
    explanation_note: str


class HealthResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    status: Literal["ok", "degraded"]
    service: str
    model_loaded: bool
    model_role: str | None = None
    scenario: str | None = None
    version: str
    load_error: str | None = None


class ModelInfoResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    project: str
    target: str
    model_role: str | None
    scenario: str | None
    model_family: str | None
    model_artifact: str
    metrics: dict[str, float]
    uncertainty_policy: dict[str, object]
    feature_policy: dict[str, object]
    input_features: list[str]
    required_fields: list[str]
    optional_fields: list[str]
    limitations: list[str]
