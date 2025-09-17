import frappe
import json
import uuid
import os
import base64
from datetime import datetime, timedelta, timezone
from functools import wraps
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend


class JWTDecorator:
    HEADER_ALG = "RSA-OAEP"
    HEADER_ENC = "A256GCM"
    HEADER_TYP = "JWE"

    # ========= Utility Methods ========= #
    @staticmethod
    def base64url_encode(data: bytes | str) -> str:
        """Encode to base64url without padding."""
        if isinstance(data, str):
            data = data.encode("utf-8")
        return base64.urlsafe_b64encode(data).decode().rstrip("=")

    @staticmethod
    def base64url_decode(data: str) -> bytes:
        """Decode base64url with proper padding."""
        return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))

    @staticmethod
    def _set_error(message, http_status=401, log_title=None):
        """Helper to standardize error responses."""
        if log_title:
            frappe.log_error(log_title, message)
        frappe.local.response["http_status_code"] = http_status
        frappe.local.response["message"] = message
        frappe.throw(message, frappe.AuthenticationError)

    # ========= RSA Keys ========= #
    @staticmethod
    @frappe.whitelist()
    def get_rsa_key(agent):
        public_key_str = frappe.db.get_value(
            "Identity Auth RSA Keys", dict(agent_id=agent), "public_key"
        )
        if not public_key_str:
            return JWTDecorator._set_error(
                "Invalid request.", 400, f"Missing public key for agent {agent}"
            )
        try:
            return serialization.load_pem_public_key(
                public_key_str.encode(), backend=default_backend()
            )
        except Exception as e:
            JWTDecorator._set_error(str(e), 400, "Failed to load public key")

    @staticmethod
    @frappe.whitelist()
    def get_rsa_private_key(agent):
        private_key_pem = frappe.db.get_value(
            "Identity Auth RSA Keys", dict(agent_id=agent), "private_key"
        )
        if not private_key_pem:
            JWTDecorator._set_error(
                "Failed to create token.", 400, f"Missing private key for agent {agent}"
            )
        return serialization.load_pem_private_key(
            private_key_pem.encode(), password=None, backend=default_backend()
        )

    # ========= Token Creation ========= #
    @staticmethod
    @frappe.whitelist()
    def create_token(practitioner_id, agent, token_type="access_token"):
        system_settings = frappe.get_doc("HealthPro Backend Settings")
        token_validity = (
            system_settings.access_token_expiry
            if token_type == "access_token"
            else system_settings.refresh_token_expiry
        )

        public_key = JWTDecorator.get_rsa_key(agent)
        if not public_key:
            JWTDecorator._set_error(
                "Failed to create token.", 400, f"Public key not found for {agent}"
            )

        payload = {
            "practitioner_id": (
                practitioner_id[0] if isinstance(practitioner_id, tuple) else practitioner_id
            ),
            "type": token_type,
            "exp": (datetime.now(timezone.utc) + timedelta(minutes=token_validity)).isoformat(),
            "iat": datetime.now(timezone.utc).isoformat(),
            "jti": str(uuid.uuid4()),
        }

        # Encrypt payload
        cek, iv = os.urandom(32), os.urandom(12)
        encrypted_cek = public_key.encrypt(
            cek,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
        )

        header = {"alg": JWTDecorator.HEADER_ALG, "enc": JWTDecorator.HEADER_ENC, "typ": JWTDecorator.HEADER_TYP}
        encoded_header = JWTDecorator.base64url_encode(json.dumps(header))
        aad = encoded_header.encode()
        aesgcm = AESGCM(cek)
        ciphertext_and_tag = aesgcm.encrypt(iv, json.dumps(payload).encode(), aad)
        ciphertext, auth_tag = ciphertext_and_tag[:-16], ciphertext_and_tag[-16:]

        return ".".join(
            [
                encoded_header,
                JWTDecorator.base64url_encode(encrypted_cek),
                JWTDecorator.base64url_encode(iv),
                JWTDecorator.base64url_encode(ciphertext),
                JWTDecorator.base64url_encode(auth_tag),
            ]
        )

    # ========= Token Decryption ========= #
    @staticmethod
    @frappe.whitelist()
    def decrypt_token(jwe_token, agent):
        try:
            parts = jwe_token.split(".")
            if len(parts) != 5:
                return JWTDecorator._set_error("Unauthorized request.", 401, "Invalid token structure")

            encoded_header, enc_cek, enc_iv, enc_ciphertext, enc_tag = parts
            header = json.loads(JWTDecorator.base64url_decode(encoded_header).decode())
            if header.get("alg") != JWTDecorator.HEADER_ALG or header.get("enc") != JWTDecorator.HEADER_ENC:
                return JWTDecorator._set_error("Unauthorized request.", 401, "Invalid token header")

            private_key = JWTDecorator.get_rsa_private_key(agent)
            cek = private_key.decrypt(
                JWTDecorator.base64url_decode(enc_cek),
                padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
            )
            iv = JWTDecorator.base64url_decode(enc_iv)
            ciphertext = JWTDecorator.base64url_decode(enc_ciphertext)
            auth_tag = JWTDecorator.base64url_decode(enc_tag)

            aesgcm = AESGCM(cek)
            payload = json.loads(aesgcm.decrypt(iv, ciphertext + auth_tag, encoded_header.encode()))

            # Expiry check
            exp = payload.get("exp")
            if exp and datetime.fromisoformat(exp).timestamp() < datetime.now(timezone.utc).timestamp():
                return JWTDecorator._set_error("Unauthorized request.", 401, "Token expired")

            return payload
        except Exception as e:
            return JWTDecorator._set_error("Unauthorized request.", 401, f"Decrypt error: {str(e)}")

    # ========= Token Validation ========= #
    @staticmethod
    @frappe.whitelist()
    def validate_token(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            request_data = frappe.form_dict or kwargs or getattr(frappe.local, "data", {}) or {}
            if not isinstance(request_data, dict):
                return JWTDecorator._set_error("Invalid request format.", 400)

            agent = request_data.get("agent")
            token = frappe.request.headers.get("X-PUID-TOKEN", "").replace("Bearer", "").strip()
            if not token:
                return JWTDecorator._set_error("Unauthorized request.", 401)

            payload = JWTDecorator.decrypt_token(token, agent)
            JWTDecorator.rba_validator(payload, getattr(frappe.request, "path", frappe.request.url), request_data)
            return fn(*args, **kwargs)
        return wrapper

    @staticmethod
    def rba_validator(token_payload, url_path, body):
        token = frappe.request.headers.get("X-PUID-TOKEN")
        blacklisted = frappe.db.exists("Token Management Record", {"access_token": token})
        if "compliance_360.api.healthpro_mobile_app.token_management.logout" in url_path:
            if token_payload.get("regulator_id") != body.get("regulator_id") or blacklisted:
                return JWTDecorator._set_error("Unauthorized request.", 401, "RBA Validation failed")

def on_request(response):
	# Check if we have a JSON response
	content_type = response.headers.get("Content-Type")
	if content_type and "application/json" in content_type:
		try:
			# Get the response data
			resp_data = json.loads(response.get_data().decode("utf-8"))

			# Remove 'exc' if present
			if "exc" in resp_data:
				del resp_data["exc"]
				response.set_data(json.dumps(resp_data).encode("utf-8"))
				response.headers["Content-Length"] = str(len(response.get_data()))

			# Remove 'exception' if present
			if "exception" in resp_data:
				del resp_data["exception"]
				response.set_data(json.dumps(resp_data).encode("utf-8"))
				response.headers["Content-Length"] = str(len(response.get_data()))

			# Remove '_exc_source' if present
			if "_exc_source" in resp_data:
				del resp_data["_exc_source"]
				response.set_data(json.dumps(resp_data).encode("utf-8"))
				response.headers["Content-Length"] = str(len(response.get_data()))

			# Remove '_server_messages' if present
			if "_server_messages" in resp_data:
				del resp_data["_server_messages"]
				response.set_data(json.dumps(resp_data).encode("utf-8"))
				response.headers["Content-Length"] = str(len(response.get_data()))

		except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
			# Not a valid JSON or other error, just return original response
			pass

	return response

