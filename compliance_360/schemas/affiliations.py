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
