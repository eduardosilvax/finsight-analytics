# 🔌 API Reference

## Base URL

```
http://localhost:8000/api/v1
```

---

## Authentication

All endpoints (except `/health`) require JWT authentication.

### Get Token

```http
POST /auth/token
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=secret
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### Use Token

```http
GET /customers
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

---

## Endpoints

### Customers

#### List Customers

```http
GET /customers?skip=0&limit=10
```

**Response:**

```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "João Silva",
      "email": "joao@example.com",
      "document_number": "12345678901",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 100,
  "page": 1,
  "pages": 10
}
```

#### Create Customer

```http
POST /customers
Content-Type: application/json

{
  "name": "Maria Santos",
  "email": "maria@example.com",
  "document_number": "98765432100",
  "phone": "+5511999999999"
}
```

#### Get Customer

```http
GET /customers/{customer_id}
```

#### Update Customer

```http
PUT /customers/{customer_id}
Content-Type: application/json

{
  "name": "Maria Santos Silva",
  "phone": "+5511888888888"
}
```

#### Delete Customer

```http
DELETE /customers/{customer_id}
```

---

### Credit Scores

#### Calculate Score

```http
POST /credit-scores/calculate
Content-Type: application/json

{
  "customer_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response:**

```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "customer_id": "550e8400-e29b-41d4-a716-446655440000",
  "score": 750,
  "risk_level": "low",
  "income_score": 85.5,
  "payment_history_score": 78.2,
  "debt_ratio_score": 82.0,
  "document_score": 90.0,
  "analysis_summary": "Cliente com bom histórico...",
  "recommendations": [
    "Manter pagamentos em dia",
    "Considerar diversificação de crédito"
  ],
  "calculated_at": "2024-01-15T10:30:00Z"
}
```

#### Get Score History

```http
GET /credit-scores/customer/{customer_id}/history?limit=10
```

---

### Documents

#### Upload Document

```http
POST /documents/upload
Content-Type: multipart/form-data

file: (binary)
customer_id: 550e8400-e29b-41d4-a716-446655440000
document_type: BANK_STATEMENT
```

**Response:**

```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "filename": "extrato_jan_2024.pdf",
  "status": "processing",
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### Get Document Status

```http
GET /documents/{document_id}
```

#### Semantic Search

```http
POST /documents/search
Content-Type: application/json

{
  "query": "qual o saldo em janeiro?",
  "customer_id": "550e8400-e29b-41d4-a716-446655440000",
  "limit": 5
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message here",
  "code": "ERROR_CODE",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Error Codes

| Code               | Status | Description               |
| ------------------ | ------ | ------------------------- |
| `VALIDATION_ERROR` | 422    | Request validation failed |
| `NOT_FOUND`        | 404    | Resource not found        |
| `UNAUTHORIZED`     | 401    | Invalid or missing token  |
| `FORBIDDEN`        | 403    | Permission denied         |
| `RATE_LIMITED`     | 429    | Too many requests         |
| `INTERNAL_ERROR`   | 500    | Server error              |

---

## Rate Limits

| Endpoint           | Limit       |
| ------------------ | ----------- |
| `/auth/*`          | 10 req/min  |
| `/customers/*`     | 100 req/min |
| `/credit-scores/*` | 30 req/min  |
| `/documents/*`     | 20 req/min  |

---

## OpenAPI Spec

Full OpenAPI specification available at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **JSON**: http://localhost:8000/openapi.json
