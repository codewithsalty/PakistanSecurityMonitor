# Pakistan Security Monitor - API Reference

## Overview

The Pakistan Security Monitor provides a set of APIs for programmatic access to security data and analytics. This document outlines the available endpoints, parameters, and response formats.

## Authentication

All API requests require authentication using an API key:

```
Authorization: Bearer YOUR_API_KEY
```

API keys can be obtained through the admin interface.

## Base URL

```
https://api.pakistansecuritymonitor.org/v1
```

For local development:

```
http://localhost:8501/api/v1
```

## Endpoints

### Incidents

#### Get All Incidents

```
GET /incidents
```

Retrieves a list of security incidents.

**Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| start_date | string | Filter by start date (YYYY-MM-DD) |
| end_date | string | Filter by end date (YYYY-MM-DD) |
| region | string | Filter by region name |
| type | string | Filter by incident type |
| severity | integer | Filter by minimum severity (1-5) |
| limit | integer | Maximum number of results (default: 100) |
| offset | integer | Result offset for pagination |

**Response:**

```json
{
  "status": "success",
  "count": 25,
  "total": 1250,
  "data": [
    {
      "id": "inc-12345",
      "title": "Explosion in Karachi market",
      "description": "An explosion occurred in a busy market...",
      "incident_date": "2023-10-15T14:30:00Z",
      "report_date": "2023-10-15T15:45:00Z",
      "location": {
        "name": "Saddar Market",
        "city": "Karachi",
        "region": "Sindh",
        "coordinates": [24.8607, 67.0011]
      },
      "type": "terrorism",
      "severity": 4,
      "casualties": {
        "killed": 3,
        "injured": 15
      },
      "sources": [
        {
          "name": "Dawn News",
          "url": "https://www.dawn.com/news/12345"
        }
      ]
    }
  ]
}
```

#### Get Incident by ID

```
GET /incidents/{incident_id}
```

Retrieves details for a specific incident.

**Response:**

```json
{
  "status": "success",
  "data": {
    "id": "inc-12345",
    "title": "Explosion in Karachi market",
    "description": "An explosion occurred in a busy market...",
    "incident_date": "2023-10-15T14:30:00Z",
    "report_date": "2023-10-15T15:45:00Z",
    "location": {
      "name": "Saddar Market",
      "city": "Karachi",
      "region": "Sindh",
      "coordinates": [24.8607, 67.0011]
    },
    "type": "terrorism",
    "severity": 4,
    "casualties": {
      "killed": 3,
      "injured": 15
    },
    "sources": [
      {
        "name": "Dawn News",
        "url": "https://www.dawn.com/news/12345"
      }
    ],
    "entities": [
      {
        "id": "ent-789",
        "name": "Group X",
        "type": "organization",
        "role": "perpetrator"
      }
    ],
    "timeline": [
      {
        "time": "2023-10-15T14:30:00Z",
        "event": "Initial explosion"
      },
      {
        "time": "2023-10-15T14:45:00Z",
        "event": "Emergency services arrived"
      }
    ]
  }
}
```

#### Create Incident

```
POST /incidents
```

Creates a new incident record.

**Request Body:**

```json
{
  "title": "Armed clash in North Waziristan",
  "description": "Armed militants clashed with security forces...",
  "incident_date": "2023-10-18T09:15:00Z",
  "location": {
    "name": "Miranshah",
    "region": "Khyber Pakhtunkhwa",
    "coordinates": [33.0001, 70.0645]
  },
  "type": "armed_conflict",
  "severity": 3,
  "casualties": {
    "killed": 2,
    "injured": 5
  },
  "sources": [
    {
      "name": "The News",
      "url": "https://www.thenews.com.pk/article/67890"
    }
  ]
}
```

**Response:**

```json
{
  "status": "success",
  "message": "Incident created successfully",
  "data": {
    "id": "inc-67890",
    "created_at": "2023-10-19T10:30:45Z"
  }
}
```

### Analytics

#### Get Incident Statistics

```
GET /analytics/statistics
```

Retrieves statistical information about incidents.

**Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| start_date | string | Filter by start date (YYYY-MM-DD) |
| end_date | string | Filter by end date (YYYY-MM-DD) |
| region | string | Filter by region name |
| group_by | string | Group results by: 'day', 'week', 'month', 'region', 'type' |

**Response:**

```json
{
  "status": "success",
  "data": {
    "total_incidents": 1250,
    "total_casualties": {
      "killed": 450,
      "injured": 1200
    },
    "by_type": {
      "terrorism": 320,
      "armed_conflict": 280,
      "civil_unrest": 410,
      "other": 240
    },
    "by_region": {
      "Sindh": 380,
      "Punjab": 290,
      "Khyber Pakhtunkhwa": 420,
      "Balochistan": 160
    },
    "by_severity": {
      "1": 320,
      "2": 410,
      "3": 280,
      "4": 180,
      "5": 60
    },
    "trend": [
      {
        "date": "2023-09-01",
        "count": 42
      },
      {
        "date": "2023-09-02",
        "count": 38
      }
    ]
  }
}
```

#### Get Hotspot Analysis

```
GET /analytics/hotspots
```

Identifies geographic hotspots of security incidents.

**Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| start_date | string | Filter by start date (YYYY-MM-DD) |
| end_date | string | Filter by end date (YYYY-MM-DD) |
| type | string | Filter by incident type |
| min_incidents | integer | Minimum incidents to qualify as hotspot (default: 5) |

**Response:**

```json
{
  "status": "success",
  "data": [
    {
      "center": [33.6844, 73.0479],
      "radius": 5,
      "incidents": 12,
      "severity_avg": 3.5,
      "primary_types": ["terrorism", "civil_unrest"]
    },
    {
      "center": [24.8607, 67.0011],
      "radius": 8,
      "incidents": 18,
      "severity_avg": 3.2,
      "primary_types": ["terrorism", "armed_conflict"]
    }
  ]
}
```

### Entities

#### Get All Entities

```
GET /entities
```

Retrieves a list of entities (people, organizations, groups).

**Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| type | string | Filter by entity type: 'person', 'organization', 'group' |
| name | string | Search by name |
| limit | integer | Maximum number of results (default: 100) |
| offset | integer | Result offset for pagination |

**Response:**

```json
{
  "status": "success",
  "count": 15,
  "total": 120,
  "data": [
    {
      "id": "ent-123",
      "name": "Group X",
      "type": "organization",
      "description": "A militant organization operating in...",
      "regions": ["Khyber Pakhtunkhwa", "FATA"],
      "incident_count": 28
    }
  ]
}
```

#### Get Entity by ID

```
GET /entities/{entity_id}
```

Retrieves details for a specific entity.

**Response:**

```json
{
  "status": "success",
  "data": {
    "id": "ent-123",
    "name": "Group X",
    "type": "organization",
    "description": "A militant organization operating in...",
    "regions": ["Khyber Pakhtunkhwa", "FATA"],
    "incident_count": 28,
    "incidents": [
      {
        "id": "inc-12345",
        "title": "Explosion in Karachi market",
        "date": "2023-10-15T14:30:00Z",
        "role": "perpetrator"
      }
    ],
    "relationships": [
      {
        "entity_id": "ent-456",
        "name": "Group Y",
        "type": "organization",
        "relationship": "allied"
      }
    ]
  }
}
```

### Locations

#### Get All Locations

```
GET /locations
```

Retrieves a list of locations.

**Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| region | string | Filter by region |
| name | string | Search by location name |
| limit | integer | Maximum number of results (default: 100) |
| offset | integer | Result offset for pagination |

**Response:**

```json
{
  "status": "success",
  "count": 25,
  "total": 350,
  "data": [
    {
      "id": "loc-123",
      "name": "Peshawar",
      "region": "Khyber Pakhtunkhwa",
      "coordinates": [34.0151, 71.5249],
      "incident_count": 45
    }
  ]
}
```

## Error Responses

All endpoints return standard error responses:

```json
{
  "status": "error",
  "code": 404,
  "message": "Incident not found"
}
```

Common error codes:

- 400: Bad Request - Invalid parameters
- 401: Unauthorized - Missing or invalid API key
- 403: Forbidden - Insufficient permissions
- 404: Not Found - Resource not found
- 429: Too Many Requests - Rate limit exceeded
- 500: Internal Server Error - Server-side error

## Rate Limiting

API requests are limited to:

- 100 requests per minute for standard API keys
- 1000 requests per minute for premium API keys

Rate limit information is included in response headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1603123456
```

## Versioning

The API uses URL versioning (v1, v2, etc.). Major changes will be introduced in new API versions, while the current version will be maintained for backward compatibility.

## Support

For API support, contact api-support@pakistansecuritymonitor.org or submit an issue through the developer portal.