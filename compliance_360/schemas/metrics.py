from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

# class CardMetrics(BaseModel):
#     total: Optional[int] = Field(default = 0)
#     trend_direction:str = Field(default = "neutral")
#     trend_value:Optional[float] = Field(default = 0.0)


class CardMetrics(BaseModel):
	total: int | None = Field(default=0)
	trend_direction: str = Field(default="neutral")
	trend_value: float | None = Field(default=0.0)
class HealthWorkers(BaseModel):
    affiliated:int | None = Field(default=0)
    non_affiliated:int | None = Field(default=0)

class ComplianceCardMetrics(BaseModel):
    overall: CardMetrics
    resolved: CardMetrics
    pending_review: CardMetrics

class MonthlyData(BaseModel):
	facilities: int
	professionals: int


class ComplianceCardTrendMetrics(BaseModel):
	data: dict[str, MonthlyData]


class LicenseMetrics(BaseModel):
	total_licenses: CardMetrics
	approved_licenses: CardMetrics
	denied_licenses: CardMetrics
	expired_licenses: CardMetrics
	in_review_licenses: CardMetrics | None
	suspended_licenses: CardMetrics | None


class DashboardLicenseMetrics(BaseModel):
	health_professionals: LicenseMetrics
	health_facilities: LicenseMetrics


class MainDashboardMetrics(BaseModel):
	new_registrations: CardMetrics
	licensed_applicants: CardMetrics
	unlicensed_applicants: CardMetrics
	health_professionals: CardMetrics
	health_workers: HealthWorkers
	health_facilities: CardMetrics
	facility_licenses: LicenseMetrics
	professional_licenses: LicenseMetrics
	compliance_trend_chart: ComplianceCardTrendMetrics
