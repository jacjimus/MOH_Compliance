📄 API Contract: License Application Request
1. Overview

This API endpoint allows external (F360,P360)clients to submit a  license application request.
The payload contains comprehensive facility details, additional metadata, and accompanying documents.

2. Endpoint Summary
HTTP Method:

POST

Endpoint URL:

`/v1/C360/license-application`

Authentication:

Type: Bearer Token (JWT)

Header:
x-access-token: Bearer <token>

Content Type:

multipart/form-data

3. Request Structure
3.1 Multipart Form Fields

This endpoint accepts a mixture of JSON fields and file uploads.

4. Request Body Schema
### 4.1 Facility Details Object
```
{
  "facility_details": {
    "facility_name": "string|null",
    "facility_fid": "string|null",
    "facility_code": "string|null",
    "registration_number": "string",
    "facility_owner": "string|null",
    "facility_owner_type": "string|null",
    "owner_board_registration_number": "string|null",
    "owner_current_license_number": "string|null",
    "facility_type": "string|null",
    "facility_category": "string|null",
    "facility_level": "string|null",
    "operational_status": "string|null",
    "approved": "string|null"
  }
}
```
4.2 Additional Facility Details Object
```
{
  "additional_details": {
    "county": "string|null",
    "sub_county": "string|nul",
    "ward": "string|null",
    "constituency": "string|null",
    "phone_number": "string|null",
    "email_address": "string|null",
    "physical_address": "string|null",
    "industry": "string|null",
    "maximum_bed_allocation": "number|null",
    "number_of_beds": "number|null",
    "open_whole_day": "boolean|null",
    "open_public_holiday": "boolean|null",
    "open_weekends": "boolean|null",
    "open_late_night": "boolean|null"
  }
}
```

4.3 Accompanying Documents Section

Files are required:
Field Name	Type	Description
certificate_document	file	PDF of certificate
payment_receipt	file	PDF of payment receipt
4.4 Comment

```
{
  "comment": "string|null"
}
```

5. Complete Example Payload (Multipart)
5.1 JSON Fields
```
{
  "facility_details": {
    "facility_name": "Kenyatta University Teaching Referral and Research Hospital",
    "facility_fid": "FID-47-118374-5",
    "facility_code": "24979",
    "registration_number": "GK-016503",
    "facility_owner": "John Doe",
    "facility_owner_type": null,
    "owner_board_registration_number": null,
    "owner_current_license_number": null,
    "facility_type": "National Teaching and Referral Hospital",
    "facility_category": null,
    "facility_level": "Level 6A",
    "operational_status": "Licensed",
    "approved": null
  },
  "additional_details": {
    "county": "Machakos",
    "sub_county": "Makueni",
    "ward": null,
    "constituency": null,
    "phone_number": "0712345678",
    "email_address": "info@kutrrh.go.ke",
    "physical_address": "KU Campus-Northern Bypass Nairobi",
    "industry": "N/A",
    "maximum_bed_allocation": 650,
    "number_of_beds": 650,
    "open_whole_day": null,
    "open_public_holiday": null,
    "open_weekends": null,
    "open_late_night": null
  },
  "comment": "Please review and issue the license."
}
```

5.2 Files (Multipart Keys)
```
attachments: {
    certificate_document: "url_to_the_document_at_f360.pdf">,
    payment_receipt: "url_to_the_receipt_at_f360.pdf>
}
```

6. Success Response
HTTP 201 — Created
```
{
  "status": "success",
  "message": "license application received successfully.",
  "application_id": "APP-2025-000123"
}
```
7. Error Responses
HTTP 400 — Validation Error
```
{
  "status": "error",
  "message": "Validation failed.",
  "errors": {
    "facility_details.facility_name": ["This field is required"]
  }
}
```

HTTP 415 — Unsupported File Format
```
{
  "status": "error",
  "message": "Invalid document format. Only PDF is allowed."
}
```

8. Notes & Considerations

The API must validate all mandatory fields.

All null fields are optional.

Files must be uploaded using multipart/form-data.

application_id must be unique per submission.
