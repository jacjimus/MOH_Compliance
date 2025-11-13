from cProfile import label

from pydantic import BaseModel, Field


class HealthProfessionalResponse(BaseModel):
	id: str
	registration_number: str
	first_name: str
	last_name: str
	type_of_practice: str
	specialty: str
	professional_cadre: str


class HealthFacilityResponse(BaseModel):
	id: str
	registration_number: str
	facility_name: str
	facility_code: str
	keph_level: str


class AffiliationsResponse(BaseModel):
	id: str
	role: str
	start_date: str
	affiliation_status: str
	employment_type: str
	end_date: str
	health_professional: HealthProfessionalResponse
	health_facility: HealthFacilityResponse

	def _to_dict(self):
		return self.model_dump()


class MetricItem(BaseModel):
	label: str
	count: int
	percentage: float
	trend: str
	trend_value: float


class HFAffiliationsMetricsResponse(BaseModel):
	by_gender: MetricItem
	by_employment_type: MetricItem
	by_category_of_practice: list[dict[str, int]] = Field(default_factory=list)
