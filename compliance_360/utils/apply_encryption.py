from collections.abc import Callable

import frappe

from compliance_360.schemas.format_response import FailedResponse, api_response

try:
	from identity_auth.identity_auth.doctype.identity_auth_settings.identity_auth_settings import (
		DictionaryManager,
	)
	from identity_auth.identity_auth.doctype.identity_auth_settings.identity_auth_settings import (
		encrypt_data_using_afyalink_keys as encryptor,
	)
except ImportError:
	frappe.throw("Failed to import encryption keys.")


class PIIEncryptionDecryption:
	def __init__(self, payload, agent: str | None = None):
		self.payload = payload
		self.agent = agent

	def encrypt_payload(self):
		try:
			return encryptor(data=self.payload, agent=self.agent)
		except frappe.ValidationError:
			frappe.log_error(
				"Failed to decrypt", "Affected agent: {} Obtained key: {}".format(self.agent, self.public_key)
			)
			FailedResponse(error="Unexpected error occurred. Please try again!")
			# return api_response(data = res.error, status = 417, success = False)
			raise frappe.ValidationError("Encryption failed.")
		except Exception as e:
			frappe.log_error("Failed to encrypt", "Affected agent: {} Error: {}".format(self.agent, str(e)))
			FailedResponse(error="Unexpected error occurred. Please try again!")
			# return api_response(data = res.error, status = 500, success = False)
			raise frappe.ValidationError("Unexpected error occurred. Please try again!")

	def decrypt_payload(self):
		try:
			return DictionaryManager(agent=self.agent).decrypt_data_v2(self.payload)
		except frappe.ValidationError as ve:
			frappe.log_error("Failed to decrypt", "Affected agent: {} Error: {}".format(self.agent, str(ve)))
			res = FailedResponse(error="Unexpected error occurred. Please try again!")
			return api_response(data=res.error, status=417, success=False)
		except Exception as e:
			frappe.log_error("Failed to decrypt", "Affected agent: {} Error: {}".format(self.agent, str(e)))
			res = FailedResponse(error="Unexpected error occurred. Please try again!")
			return api_response(data=res.error, status=500, success=False)
