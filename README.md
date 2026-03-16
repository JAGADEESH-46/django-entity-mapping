# Django Modular Entity & Mapping System

A fully modular Django REST Framework backend for managing **Vendors, Products, Courses, Certifications** and their mappings — built exclusively using `APIView` and documented with `drf-yasg`.

---

## Project Structure

```
django_project/
├── core/                          # Project config (settings, urls, wsgi, utils)
│   ├── settings.py
│   ├── urls.py
│   └── utils.py                   # Shared abstract models + utility functions
├── vendor/                        # Master app
├── product/                       # Master app
├── course/                        # Master app
├── certification/                 # Master app
├── vendor_product_mapping/        # Mapping app
├── product_course_mapping/        # Mapping app
├── course_certification_mapping/  # Mapping app
├── management/
│   └── commands/
│       └── seed_data.py           # Bonus: seed script
├── tests/
│   └── test_all.py                # Unit tests
├── manage.py
└── requirements.txt
```

Each app contains its own: `models.py`, `serializers.py`, `views.py`, `urls.py`, `admin.py`, `apps.py`.

---

## Setup Instructions

### 1. Clone / copy the project

```bash
cd django_project
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py makemigrations vendor product course certification \
    vendor_product_mapping product_course_mapping course_certification_mapping
python manage.py migrate
```

### 5. Create a superuser (optional, for Django admin)

```bash
python manage.py createsuperuser
```

### 6. Seed sample data (optional)

```bash
python manage.py seed_data
```

### 7. Run the development server

```bash
python manage.py runserver
```

---

## Installed Apps

| App | Type |
|-----|------|
| `vendor` | Master entity |
| `product` | Master entity |
| `course` | Master entity |
| `certification` | Master entity |
| `vendor_product_mapping` | Mapping |
| `product_course_mapping` | Mapping |
| `course_certification_mapping` | Mapping |

---

## API Documentation

| URL | Description |
|-----|-------------|
| `http://localhost:8000/swagger/` | Swagger UI (interactive) |
| `http://localhost:8000/redoc/` | ReDoc UI |
| `http://localhost:8000/swagger.json` | Raw OpenAPI schema |
| `http://localhost:8000/admin/` | Django Admin |

---

## API Endpoints

### Master Entities

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/vendors/` | List vendors |
| POST | `/api/vendors/` | Create vendor |
| GET | `/api/vendors/<id>/` | Retrieve vendor |
| PUT | `/api/vendors/<id>/` | Full update |
| PATCH | `/api/vendors/<id>/` | Partial update |
| DELETE | `/api/vendors/<id>/` | Delete vendor |

_(Same pattern for `/api/products/`, `/api/courses/`, `/api/certifications/`)_

### Mapping APIs

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/vendor-product-mappings/` | List mappings |
| POST | `/api/vendor-product-mappings/` | Create mapping |
| GET | `/api/vendor-product-mappings/<id>/` | Retrieve |
| PUT | `/api/vendor-product-mappings/<id>/` | Full update |
| PATCH | `/api/vendor-product-mappings/<id>/` | Partial update |
| DELETE | `/api/vendor-product-mappings/<id>/` | Delete |

_(Same pattern for `/api/product-course-mappings/` and `/api/course-certification-mappings/`)_

---

## Query Parameter Filters

| Endpoint | Filter Param | Example |
|----------|-------------|---------|
| `/api/vendors/` | `is_active` | `?is_active=true` |
| `/api/products/` | `is_active`, `vendor_id` | `?vendor_id=1` |
| `/api/courses/` | `is_active`, `product_id` | `?product_id=2` |
| `/api/certifications/` | `is_active`, `course_id` | `?course_id=3` |
| `/api/vendor-product-mappings/` | `vendor_id`, `product_id`, `is_active`, `primary_mapping` | `?vendor_id=1` |
| `/api/product-course-mappings/` | `product_id`, `course_id`, `is_active`, `primary_mapping` | `?product_id=1` |
| `/api/course-certification-mappings/` | `course_id`, `certification_id`, `is_active`, `primary_mapping` | `?course_id=1` |

---

## Validation Rules

- `name` and `code` are required for all master entities
- `code` must be **unique** (case-insensitive); stored as uppercase
- **Duplicate mappings** (same parent + child pair) are rejected with `400`
- **Only one `primary_mapping=True`** is allowed per parent at each mapping level
- Invalid foreign key IDs return a `400` error via DRF serializer validation

---

## Response Format

All responses follow a consistent envelope:

**Success:**
```json
{
  "success": true,
  "data": { ... }
}
```

**Error:**
```json
{
  "success": false,
  "errors": { "field": ["error message"] }
}
```

---

## Running Tests

```bash
python manage.py test tests
```

Tests cover:
- Serializer validation (unique code, blank name, code uppercasing)
- CRUD for all master entities
- Duplicate mapping prevention
- Single primary mapping enforcement
- Query param filtering

---

## API Usage Examples

### Create a Vendor

```bash
curl -X POST http://localhost:8000/api/vendors/ \
  -H "Content-Type: application/json" \
  -d '{"name": "TechCorp", "code": "TECHCORP", "description": "A tech vendor"}'
```

### Create a Vendor-Product Mapping

```bash
curl -X POST http://localhost:8000/api/vendor-product-mappings/ \
  -H "Content-Type: application/json" \
  -d '{"vendor": 1, "product": 1, "primary_mapping": true}'
```

### Filter Products by Vendor

```bash
curl http://localhost:8000/api/products/?vendor_id=1
```

### Partial Update a Course

```bash
curl -X PATCH http://localhost:8000/api/courses/1/ \
  -H "Content-Type: application/json" \
  -d '{"description": "Updated description"}'
```
