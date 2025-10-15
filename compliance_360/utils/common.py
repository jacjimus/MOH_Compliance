from typing import Optional, Union, Any

def parse_param(param: Optional[str], fallback=None) -> Union[str, Optional[Any]]:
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
	if param and isinstance(param, str) and " " in param:
		param = param.lower().strip()
	if param and isinstance(param, str):
		param = param.lower().strip()
	if not param and fallback is not None and isinstance(fallback, str):
		param = fallback

	return param
