import gc
import logging
import os
import traceback
import urllib.request
from pathlib import Path
from typing import Any, Dict

import joblib
import numpy as np
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sklearn.preprocessing import LabelEncoder


current_file = Path(__file__).resolve()
if len(current_file.parents) > 2:
    ROOT_DIR = current_file.parents[2]
else:
    ROOT_DIR = current_file.parent
APP_DIR = current_file.parent
STATIC_DIR = APP_DIR / "static"
ARTIFACT_DIR = ROOT_DIR / "models"
HF_BASE_URL = "https://huggingface.co/datasets/Ebantbail/student-ml-models/resolve/main/{filename}"
MODEL_FILENAME = "model.pkl"
SCALER_FILENAME = "scaler.pkl"
ENCODER_FILENAME = "label_encoders.pkl"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
gc.collect()

FEATURE_COLUMNS = [
    "Major_Category",
    "Year_of_Study",
    "Pre_Semester_GPA",
    "Weekly_GenAI_Hours",
    "Primary_Use_Case",
    "Prompt_Engineering_Skill",
    "Tool_Diversity",
    "Paid_Subscription",
    "Traditional_Study_Hours",
    "Perceived_AI_Dependency",
    "Institutional_Policy",
    "Anxiety_Level_During_Exams",
    "Skill_Retention_Score",
    "Burnout_Risk_Level",
]

SCALER_COLUMNS = [
    "Pre_Semester_GPA",
    "Weekly_GenAI_Hours",
    "Traditional_Study_Hours",
    "Perceived_AI_Dependency",
    "Anxiety_Level_During_Exams",
    "Skill_Retention_Score",
]

CATEGORICAL_COLUMNS = [
    "Major_Category",
    "Year_of_Study",
    "Primary_Use_Case",
    "Prompt_Engineering_Skill",
    "Paid_Subscription",
    "Institutional_Policy",
    "Burnout_Risk_Level",
]

NUMERIC_COLUMNS = SCALER_COLUMNS + ["Tool_Diversity"]

logger = logging.getLogger("student_predictor")
logging.basicConfig(level=logging.INFO)

model: Any = None
scaler: Any = None
encoders: Dict[str, LabelEncoder] = {}
startup_error: str | None = None


def _download_artifact(filename: str) -> Path:
    artifact_path = ARTIFACT_DIR / filename
    if artifact_path.exists():
        return artifact_path

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    download_url = HF_BASE_URL.format(filename=filename)
    try:
        logger.info("Downloading %s from %s", filename, download_url)
        urllib.request.urlretrieve(download_url, artifact_path)
        logger.info("Downloaded %s to %s", filename, artifact_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to download artifact '{filename}' from Hugging Face: {exc}") from exc

    return artifact_path


def _ensure_artifacts() -> None:
    for filename in (MODEL_FILENAME, SCALER_FILENAME, ENCODER_FILENAME):
        _download_artifact(filename)


def get_artifacts() -> None:
    global model, scaler, encoders, startup_error

    if model is not None and scaler is not None and encoders:
        return

    try:
        _ensure_artifacts()

        model_path = ARTIFACT_DIR / MODEL_FILENAME
        scaler_path = ARTIFACT_DIR / SCALER_FILENAME
        encoder_path = ARTIFACT_DIR / ENCODER_FILENAME

        model_temp = joblib.load(model_path)
        gc.collect()
        scaler_temp = joblib.load(scaler_path)
        gc.collect()
        encoders_temp = joblib.load(encoder_path)
        gc.collect()

        if not isinstance(encoders_temp, dict):
            raise TypeError("Encoder artifact must be a dictionary of label encoders.")

        model = model_temp
        scaler = scaler_temp
        encoders = encoders_temp

        startup_error = None
        logger.info("Model artifacts loaded successfully.")
    except Exception as exc:
        startup_error = str(exc)
        logger.exception("Error loading model artifacts")
        raise


def _canonicalize_label(value: Any) -> str:
    if value is None:
        return ""

    if isinstance(value, bool):
        return "true" if value else "false"

    text = str(value).strip()
    if not text:
        return ""

    text = text.replace("_", " ").strip()
    return " ".join(text.split()).lower()


def _normalize_categorical_value(value: Any, column: str) -> str:
    if value is None:
        return ""

    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if column == "Paid_Subscription":
            return "TRUE" if int(value) == 1 else "FALSE"
        return str(int(value)) if float(value).is_integer() else str(value)

    text = str(value).strip()
    if not text:
        return ""

    if column == "Paid_Subscription":
        lowered = _canonicalize_label(text)
        if lowered in {"1", "true", "yes", "y", "t", "نعم", "ن", "صح", "صحیح", "صح"}:
            return "TRUE"
        if lowered in {"0", "false", "no", "n", "f", "لا", "ل"}:
            return "FALSE"

    return text


def _build_feature_array(payload: dict[str, Any]) -> np.ndarray:
    if scaler is None or model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Model artifacts are unavailable: {startup_error or 'unknown error'}",
        )

    feature_values: list[Any] = []

    for column in FEATURE_COLUMNS:
        if column not in payload:
            raise ValueError(f"Missing required field '{column}'")
        feature_values.append(payload[column])

    for index, column in enumerate(FEATURE_COLUMNS):
        if column in CATEGORICAL_COLUMNS:
            encoder = encoders.get(column)
            if encoder is None:
                raise ValueError(f"Missing encoder for categorical field '{column}'")

            normalized_value = _canonicalize_label(_normalize_categorical_value(feature_values[index], column))
            encoder_classes = [str(c) for c in getattr(encoder, "classes_", []) if c is not None]
            normalized_class_map = {
                _canonicalize_label(class_value): class_value
                for class_value in encoder_classes
                if class_value is not None
            }

            chosen_value = normalized_class_map.get(normalized_value)
            if chosen_value is None:
                logger.warning(
                    "Unknown label for %s: %s; falling back to first encoder class %s",
                    column,
                    feature_values[index],
                    encoder_classes[0] if encoder_classes else None,
                )
                chosen_value = encoder_classes[0] if encoder_classes else ""

            if chosen_value:
                try:
                    feature_values[index] = int(encoder.transform([chosen_value])[0])
                except Exception as exc:
                    raise ValueError(
                        f"Unable to encode value '{chosen_value}' for field '{column}': {exc}"
                    ) from exc
            else:
                feature_values[index] = 0

    scale_values: list[float] = []
    for column in SCALER_COLUMNS:
        value = feature_values[FEATURE_COLUMNS.index(column)]
        if value is None:
            raise ValueError(f"Invalid numeric value for '{column}'")
        try:
            numeric_value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid numeric value for '{column}'") from None
        scale_values.append(numeric_value)

    scaled_numeric = scaler.transform([scale_values])[0]
    final_values: list[float] = []
    scaled_iter = iter(scaled_numeric)

    for column in FEATURE_COLUMNS:
        if column in SCALER_COLUMNS:
            final_values.append(float(next(scaled_iter)))
        else:
            final_values.append(float(feature_values[FEATURE_COLUMNS.index(column)]))

    return np.array([final_values], dtype=float)


class StudentInput(BaseModel):
    Major_Category: str = Field(..., description="Academic major category")
    Year_of_Study: str = Field(..., description="Current academic year")
    Pre_Semester_GPA: float = Field(..., ge=0.0, description="GPA before the current semester")
    Weekly_GenAI_Hours: float = Field(..., ge=0.0, description="Weekly hours spent using generative AI tools")
    Primary_Use_Case: str = Field(..., description="Primary generative AI use case")
    Prompt_Engineering_Skill: str = Field(..., description="Prompt engineering skill level")
    Tool_Diversity: int = Field(..., ge=0, description="Number of tools the student uses")
    Paid_Subscription: bool = Field(..., description="Whether the student has a paid subscription")
    Traditional_Study_Hours: float = Field(..., ge=0.0, description="Weekly study hours without AI support")
    Perceived_AI_Dependency: int = Field(..., ge=0, description="Self-reported AI dependency level")
    Institutional_Policy: str = Field(..., description="Institutional policy attitude")
    Anxiety_Level_During_Exams: int = Field(..., ge=0, description="Self-reported anxiety level during exams")
    Skill_Retention_Score: float = Field(..., ge=0.0, description="Skill retention score")
    Burnout_Risk_Level: str = Field(..., description="Burnout risk level")


class PredictionResponse(BaseModel):
    success: bool
    prediction: Any
    message: str


origins = [origin.strip() for origin in ("*" if not os.getenv("CORS_ALLOWED_ORIGINS") else os.getenv("CORS_ALLOWED_ORIGINS", "")).split(",") if origin.strip()]
allow_credentials = len(origins) > 0 and "*" not in origins


app = FastAPI(title="Student Impact Prediction API", version="1.0.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"success": False, "message": "Invalid request payload", "detail": exc.errors()},
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.detail},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception while processing request")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "message": "Internal server error"},
    )


@app.get("/", response_class=HTMLResponse)
def read_root() -> HTMLResponse:
    index_file = APP_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Index file not found.")
    return HTMLResponse(content=index_file.read_text(encoding="utf-8"), status_code=status.HTTP_200_OK)


async def _parse_predict_payload(request: Request) -> dict[str, Any]:
    try:
        payload = await request.json()
        if not isinstance(payload, dict):
            raise ValueError("JSON payload must be an object")
        return payload
    except Exception:
        form_data = await request.form()
        return {key: value for key, value in form_data.items()}


@app.post("/predict", response_model=PredictionResponse)
@app.post("/predict/", response_model=PredictionResponse)
async def predict(request: Request) -> PredictionResponse:
    try:
        raw_payload = await _parse_predict_payload(request)
        logger.info("/predict payload: %s", raw_payload)

        student_data = StudentInput.model_validate(raw_payload)
        payload = student_data.model_dump()

        get_artifacts()
        features = _build_feature_array(payload)
        prediction = model.predict(features)
        raw_prediction = prediction[0]
        if hasattr(raw_prediction, "item"):
            raw_prediction = raw_prediction.item()

        return PredictionResponse(
            success=True,
            prediction=raw_prediction,
            message="Prediction completed successfully.",
        )
    except HTTPException:
        raise
    except Exception as exc:
        traceback.print_exc()
        logger.exception("Prediction failed")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    