from pathlib import Path

from fastapi import FastAPI
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field

from src.reporting.pipeline import run_pipeline

app = FastAPI(title="Business Reporting API")


class ReportRequest(BaseModel):
    data_dir: str = Field(default="data/raw")
    output_path: str = Field(
        default="data/processed/client_report.xlsx"
    )


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/report/run")
def run_report(request: ReportRequest):
    try:
        result = run_pipeline(
            data_dir=Path(request.data_dir),
            output_path=Path(request.output_path),
        )

        return jsonable_encoder({
            "status": "success",
            "report_path": str(result["report_path"]),
            "message": "Pipeline executed successfully and Excel report generated!",
        })

    except ValueError as exc:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc