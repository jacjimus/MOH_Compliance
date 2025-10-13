from compliance_360.utils.apply_encryption import DictionaryManager
import frappe
from typing import Optional, Union

def encrypt_data_using_client_keys(**kwargs):
	data = kwargs.get("data")
	agent = kwargs.get("agent")
	if not agent:
		return {"status": "error", "message": "Agent is required for encryption"}

	from identity_auth.identity_auth.doctype.identity_auth_settings.identity_auth_settings import (
		DictionaryManager,
	)
	from identity_auth.identity_auth.api.get_agent_keys import get_afyalink_agent_keys

	settings = frappe.get_doc("Identity Auth Settings")
	public_key_res = get_afyalink_agent_keys(agent=agent)

	if isinstance(public_key_res, dict) and public_key_res.get("status") == "error":
		return public_key_res

	try:
		encrypter = DictionaryManager(
			private_key_str=settings.default_hie_private_key,
			public_key_str=public_key_res,
		)
		encrypted_data = encrypter.encrypt_data_v2(data)
		return encrypted_data
	except Exception as e:
		return {"status": "error", "message": f"Encryption failed: {str(e)}"}


def parse_param(param: Optional[str], fallback=None) -> Union[Optional[str], int, float, bool]:
	parsed_param: Union[Optional[str], int, float, bool] = fallback

	if isinstance(fallback, int):
		parsed_param = int(param) if param else fallback
	if isinstance(fallback, float):
		parsed_param = float(param) if param else fallback
	if isinstance(fallback, bool):
		parsed_param = bool(param) if param else fallback
	if param and isinstance(param, str) and "+" in param:
		parsed_param = param.replace("+", " ").lower().strip()
	elif param and isinstance(param, str) and "%20" in param:
		parsed_param = param.replace("%20", " ").lower().strip()
	elif param and isinstance(param, str) and "%2B" in param:
		parsed_param = param.replace("%2B", "+").lower().strip()
	else :
		parsed_param = param



	return parsed_param
