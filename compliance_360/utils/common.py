from typing import Optional, Union, Any, List
from compliance_360.schemas.license_record import LicenseRecord


def parse_param(param: Optional[str], fallback=None, preserve_case=True) -> Union[str, Optional[Any]]:
	if isinstance(fallback, int):
		param = int(param) if param else fallback
	if isinstance(fallback, float):
		param = float(param) if param else fallback
	if isinstance(fallback, bool):
		param = bool(param) if param else fallback
	if param and isinstance(param, str) and "+" in param:
		param = param.replace("+", " ").lower().strip()
	if param and isinstance(param, str) and "%20" in param:
		param = param.replace("%20", " ").lower().strip()
	if param and isinstance(param, str) and " " in param and not preserve_case:
		param = param.lower().strip()
	if param and isinstance(param, str) and preserve_case:
		param = param
	if param and isinstance(param, str) and not preserve_case:
		param = param.lower().strip()
	if not param and fallback is not None and isinstance(fallback, str):
		param = fallback

	return param

def extract_license_record_fields(licenses: List[Any]) -> List[LicenseRecord]:
	"""
	Extract license fields from a given license doctype.
	"""
	return [
		LicenseRecord(
			license_reference=field.license_reference if field.license_reference else None,
			license_type=field.license_type if field.license_type else "",
			license_status=field.license_status if field.license_status else None,
			payment_status=field.payment_status if field.payment_status else None,
			category_of_practice=field.license_type if field.license_type else None,
			comments=field.comments if field.comments else None,
			).model_dump()
		for field in licenses
	]

def get_license_action_dict(license_actions: List[Any]):
	return {action["id"]: action["action"] for action in license_actions}
