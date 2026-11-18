import csv
import io
import re
from fastapi import HTTPException, UploadFile

MAX_FILE_SIZE=5*1024*1024
MAX_EMPLOYEES=1000
REQUIRED_COLUMNS={
    "employee_id",
    "name",
    "email",
    "department",
    "job_role",
}

ALLOWED_COLUMNS=REQUIRED_COLUMNS|{
    "phone",
    "location",
    "preferred_language",
    "description",
}

EMAIL_PATTERN=re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

async def validate_employee_csv(file:UploadFile)->list[dict]:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400,"Please upload a CSV file.")
    content=await file.read(MAX_FILE_SIZE+1)
    if not content:
        raise HTTPException(400,"The uploaded CSV is empty.")
    if len(content)>MAX_FILE_SIZE:
        raise HTTPException(413,"CSV file cannot exceed 5 MB.")

    try:
        decoded=content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(400,"CSV must use UTF-8 encoding.")

    reader=csv.DictReader(io.StringIO(decoded))
    if not reader.fieldnames:
        raise HTTPException(400,"CSV header row is missing.")

    headers=[header.strip() for header in reader.fieldnames if header]
    reader.fieldnames=headers

    if len(headers)!=len(reader.fieldnames):
        raise HTTPException(400,"CSV contains an empty column name.")

    if len(headers)!=len(set(headers)):
        raise HTTPException(400,"CSV contains duplicate column names.")

    if set(headers)-ALLOWED_COLUMNS:
        raise HTTPException(400, "CSV contains unsupported columns.")

    missing=REQUIRED_COLUMNS-set(headers)

    if missing:
        raise HTTPException(400,f"Missing required columns:{', '.join(sorted(missing))}",)

    employees=[]
    seen_ids=set()
    seen_emails=set()
    errors=[]

    for row_number,row in enumerate(reader,start=2):
        if None in row:
            errors.append(f"Row {row_number}: unexpected extra values.")
            continue

        employee={
            key:(row.get(key) or "").strip()
            for key in ALLOWED_COLUMNS
        }

        if not any(employee.values()):
            continue

        missing_values=[
            field
            for field in REQUIRED_COLUMNS
            if not employee[field]
        ]

        if missing_values:
            errors.append(f"Row {row_number}: missing {', '.join(sorted(missing_values))}.")
            continue

        if len(employee["employee_id"])>100:
            errors.append(f"Row {row_number}: employee_id is too long.")
            continue

        if len(employee["name"])>150:
            errors.append(f"Row {row_number}: name is too long.")
            continue

        if len(employee["email"])>254 or not EMAIL_PATTERN.fullmatch(employee["email"]):
            errors.append(f"Row {row_number}: invalid email address.")
            continue

        if employee["employee_id"] in seen_ids:
            errors.append(f"Row {row_number}: duplicate employee_id.")
            continue

        normalized_email = employee["email"].casefold()
        if normalized_email in seen_emails:
            errors.append(f"Row {row_number}: duplicate email address.")
            continue
        if employee["phone"] and not re.fullmatch(r"[+0-9() -]{7,30}", employee["phone"]):
            errors.append(f"Row {row_number}: invalid phone number.")
            continue
        if len(employee["department"])>100:
            errors.append(f"Row {row_number}: department is too long.")
            continue

        if len(employee["job_role"])>100:
            errors.append(f"Row {row_number}: job_role is too long.")
            continue

        if len(employee["location"])>150:
            errors.append(f"Row {row_number}: location is too long.")
            continue

        if len(employee["preferred_language"])>50:
            errors.append(f"Row {row_number}: preferred_language is too long.")
            continue

        if len(employee["description"])>2000:
            errors.append(f"Row {row_number}: description is too long.")
            continue

        employee["email"]=normalized_email
        seen_ids.add(employee["employee_id"])
        seen_emails.add(normalized_email)
        employees.append(employee)

        if len(employees)>MAX_EMPLOYEES:
            raise HTTPException(400,f"A maximum of {MAX_EMPLOYEES} employees is allowed.")

    if errors:
        raise HTTPException(
            status_code=422,
            detail={
                "message":"CSV validation failed. No records were saved.",
                "errors":errors[:50],
                "total_errors":len(errors),
            },
        )

    if not employees:
        raise HTTPException(400,"CSV contains no employee records.")

    return employees
