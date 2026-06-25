# 🔌 Backend Integration Guide - HazardMesh

## 📋 Overview
This guide explains how to integrate the HazardMesh UI with real backend services, Confluent Cloud, and live data streams instead of the current simulation.

---

## 🏗️ Architecture Changes Required

### Current (Simulation Mode)
```
UI → Simulated Services → Fake Data → UI Display
```

### Production (Real Mode)
```
Real Vehicles → Confluent Cloud → Backend APIs → UI Display
                     ↓
                 ML Service
                     ↓
              Authority APIs
```

---

## 🔄 Integration Points

### **1. Vehicle Sensor Data Stream**

#### **Current Implementation**
- File: `src/services/sensorDataGenerator.ts`
- Generates fake sensor data locally

#### **Real Implementation Required**
Create a new service: `src/services/confluentConsumer.ts`

```typescript
// Expected Data Format from Confluent Cloud
interface RealTimeSensorData {
  vehicleId: string;
  timestamp: number;
  location: {
    lat: number;
    lng: number;
    altitude?: number;
  };
  sensors: {
    accelerometer: {
      x: number;  // m/s² (-20 to 20)
      y: number;
      z: number;
    };
    gyroscope: {
      x: number;  // rad/s (-5 to 5)
      y: number;
      z: number;
    };
    speed: number;  // km/h (0-120)
  };
  metadata?: {
    vehicleModel?: string;
    routeId?: string;
  };
}

// WebSocket or Server-Sent Events Connection
class ConfluentConsumer {
  private ws: WebSocket;
  
  constructor(confluentEndpoint: string, apiKey: string) {
    // Connect to Confluent Cloud REST Proxy or WebSocket
    this.ws = new WebSocket(`${confluentEndpoint}?apiKey=${apiKey}`);
  }
  
  subscribe(topic: string, callback: (data: RealTimeSensorData) => void) {
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      callback(data);
    };
  }
}
```

#### **Environment Variables Needed**
```env
VITE_CONFLUENT_ENDPOINT=wss://your-cluster.confluent.cloud/ws
VITE_CONFLUENT_API_KEY=your-api-key
VITE_CONFLUENT_API_SECRET=your-api-secret
VITE_CONFLUENT_TOPIC=vehicle-sensor-data
```

---

### **2. ML Model Pothole Detection**

#### **Current Implementation**
- File: `src/services/mlModelSimulator.ts`
- Simulates ML detection locally with random confidence

#### **Real Implementation Required**
Create: `src/services/mlModelClient.ts`

```typescript
// Expected Request Format to ML Service
interface MLAnalysisRequest {
  sensorData: RealTimeSensorData;
  vehicleId: string;
  timestamp: number;
}

// Expected Response Format from ML Service
interface MLAnalysisResponse {
  isPothole: boolean;
  confidence: number;  // 0-100
  severity: 'low' | 'medium' | 'high';
  location: {
    lat: number;
    lng: number;
  };
  analysisTimestamp: number;
  modelVersion: string;
  features?: {
    vibrationScore: number;
    tiltScore: number;
    speedAnomalyScore: number;
  };
}

class MLModelClient {
  private apiEndpoint: string;
  private apiKey: string;
  
  constructor(endpoint: string, apiKey: string) {
    this.apiEndpoint = endpoint;
    this.apiKey = apiKey;
  }
  
  async analyzeSensorData(data: RealTimeSensorData): Promise<MLAnalysisResponse> {
    const response = await fetch(`${this.apiEndpoint}/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.apiKey}`,
      },
      body: JSON.stringify({
        sensorData: data,
        vehicleId: data.vehicleId,
        timestamp: data.timestamp,
      }),
    });
    
    return await response.json();
  }
}
```

#### **Environment Variables Needed**
```env
VITE_ML_API_ENDPOINT=https://your-ml-service.com/api/v1
VITE_ML_API_KEY=your-ml-api-key
VITE_ML_CONFIDENCE_THRESHOLD=70
```

---

### **3. Authority Notification System**

#### **Current Implementation**
- File: `src/services/agentNotifier.ts`
- Generates fake ticket IDs locally

#### **Real Implementation Required**
Create: `src/services/authorityNotifier.ts`

```typescript
// Expected Request Format to Authority API
interface NotificationRequest {
  pothole: {
    id: string;
    location: {
      lat: number;
      lng: number;
      address?: string;  // Reverse geocoded address
    };
    severity: 'low' | 'medium' | 'high';
    confidence: number;
    detectedAt: number;
    detectedBy: string;  // vehicleId
  };
  images?: string[];  // Base64 or URLs if available
  priority: 'low' | 'medium' | 'high' | 'critical';
}

// Expected Response Format from Authority API
interface NotificationResponse {
  success: boolean;
  ticketId: string;  // Format: TICKET-BLR-{timestamp}-{id}
  ticketStatus: 'submitted' | 'acknowledged' | 'in_progress' | 'resolved';
  estimatedResponseTime?: number;  // hours
  assignedTo?: string;
  message?: string;
}

class AuthorityNotifier {
  private apiEndpoint: string;
  private apiKey: string;
  
  constructor(endpoint: string, apiKey: string) {
    this.apiEndpoint = endpoint;
    this.apiKey = apiKey;
  }
  
  async sendNotification(pothole: Pothole): Promise<NotificationResponse> {
    const response = await fetch(`${this.apiEndpoint}/tickets`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.apiKey}`,
      },
      body: JSON.stringify({
        pothole: {
          id: pothole.id,
          location: pothole.location,
          severity: pothole.severity,
          confidence: pothole.confidence,
          detectedAt: pothole.detectedAt,
          detectedBy: pothole.detectedBy,
        },
        priority: this.calculatePriority(pothole.severity),
      }),
    });
    
    return await response.json();
  }
  
  private calculatePriority(severity: string): string {
    switch (severity) {
      case 'high': return 'critical';
      case 'medium': return 'high';
      default: return 'medium';
    }
  }
}
```

#### **Environment Variables Needed**
```env
VITE_AUTHORITY_API_ENDPOINT=https://bangalore-roads.gov.in/api/v1
VITE_AUTHORITY_API_KEY=your-authority-api-key
```

---

### **4. Real-Time Vehicle Tracking**

#### **Current Implementation**
- File: `src/services/vehicleSimulator.ts`
- Simulates vehicle movement along predefined routes

#### **Real Implementation Required**
Create: `src/services/vehicleTracker.ts`

```typescript
// Expected Data Format for Vehicle Positions
interface VehiclePosition {
  vehicleId: string;
  location: {
    lat: number;
    lng: number;
  };
  heading: number;  // degrees (0-360)
  speed: number;    // km/h
  timestamp: number;
  status: 'active' | 'idle' | 'offline';
}

// WebSocket connection for real-time vehicle tracking
class VehicleTracker {
  private ws: WebSocket;
  private vehicles: Map<string, VehiclePosition> = new Map();
  
  constructor(trackingEndpoint: string, apiKey: string) {
    this.ws = new WebSocket(`${trackingEndpoint}?apiKey=${apiKey}`);
    
    this.ws.onmessage = (event) => {
      const position: VehiclePosition = JSON.parse(event.data);
      this.vehicles.set(position.vehicleId, position);
    };
  }
  
  getActiveVehicles(): VehiclePosition[] {
    return Array.from(this.vehicles.values())
      .filter(v => v.status === 'active');
  }
  
  subscribeToVehicle(vehicleId: string, callback: (position: VehiclePosition) => void) {
    // Subscribe to specific vehicle updates
  }
}
```

#### **Environment Variables Needed**
```env
VITE_VEHICLE_TRACKING_ENDPOINT=wss://tracking.hazardmesh.app/ws
VITE_VEHICLE_TRACKING_API_KEY=your-tracking-api-key
```

---

## 🔧 Code Changes Required

### **Step 1: Create Environment Configuration**

Create: `src/config/environment.ts`

```typescript
export const config = {
  mode: import.meta.env.VITE_MODE || 'simulation', // 'simulation' or 'production'
  
  confluent: {
    endpoint: import.meta.env.VITE_CONFLUENT_ENDPOINT,
    apiKey: import.meta.env.VITE_CONFLUENT_API_KEY,
    apiSecret: import.meta.env.VITE_CONFLUENT_API_SECRET,
    topic: import.meta.env.VITE_CONFLUENT_TOPIC,
  },
  
  mlService: {
    endpoint: import.meta.env.VITE_ML_API_ENDPOINT,
    apiKey: import.meta.env.VITE_ML_API_KEY,
    confidenceThreshold: Number(import.meta.env.VITE_ML_CONFIDENCE_THRESHOLD) || 70,
  },
  
  authority: {
    endpoint: import.meta.env.VITE_AUTHORITY_API_ENDPOINT,
    apiKey: import.meta.env.VITE_AUTHORITY_API_KEY,
  },
  
  vehicleTracking: {
    endpoint: import.meta.env.VITE_VEHICLE_TRACKING_ENDPOINT,
    apiKey: import.meta.env.VITE_VEHICLE_TRACKING_API_KEY,
  },
};
```

### **Step 2: Create Service Factory**

Create: `src/services/serviceFactory.ts`

```typescript
import { config } from '../config/environment';
import { SensorDataGenerator } from './sensorDataGenerator';
import { ConfluentConsumer } from './confluentConsumer';
import { MLModelSimulator } from './mlModelSimulator';
import { MLModelClient } from './mlModelClient';
import { AgentNotifier } from './agentNotifier';
import { AuthorityNotifier } from './authorityNotifier';

export class ServiceFactory {
  static createSensorService() {
    if (config.mode === 'production') {
      return new ConfluentConsumer(
        config.confluent.endpoint,
        config.confluent.apiKey
      );
    }
    return new SensorDataGenerator();
  }
  
  static createMLService() {
    if (config.mode === 'production') {
      return new MLModelClient(
        config.mlService.endpoint,
        config.mlService.apiKey
      );
    }
    return new MLModelSimulator();
  }
  
  static createNotificationService() {
    if (config.mode === 'production') {
      return new AuthorityNotifier(
        config.authority.endpoint,
        config.authority.apiKey
      );
    }
    return new AgentNotifier();
  }
}
```

### **Step 3: Update useSimulation Hook**

Modify: `src/hooks/useSimulation.ts`

```typescript
import { ServiceFactory } from '../services/serviceFactory';

export const useSimulation = () => {
  // Replace direct service instantiation with factory
  const sensorService = useRef(ServiceFactory.createSensorService());
  const mlService = useRef(ServiceFactory.createMLService());
  const notificationService = useRef(ServiceFactory.createNotificationService());
  
  // Rest of the code remains the same
  // Services will automatically use real or simulated implementations
};
```

---

## 📡 API Endpoints Specification

### **1. Confluent Cloud REST Proxy**

#### **Endpoint**: `GET /topics/{topic}/messages`
**Purpose**: Consume sensor data from Confluent topic

**Headers**:
```
Authorization: Basic {base64(apiKey:apiSecret)}
Content-Type: application/vnd.kafka.json.v2+json
```

**Response**:
```json
[
  {
    "key": "vehicle-123",
    "value": {
      "vehicleId": "V-HM-123",
      "timestamp": 1719112345678,
      "location": {
        "lat": 12.9716,
        "lng": 77.5946
      },
      "sensors": {
        "accelerometer": { "x": 0.5, "y": 0.3, "z": 9.8 },
        "gyroscope": { "x": 0.1, "y": 0.2, "z": 0.0 },
        "speed": 45.5
      }
    },
    "partition": 0,
    "offset": 12345
  }
]
```

---

### **2. ML Model Analysis API**

#### **Endpoint**: `POST /api/v1/analyze`
**Purpose**: Analyze sensor data for pothole detection

**Request**:
```json
{
  "sensorData": {
    "vehicleId": "V-HM-123",
    "timestamp": 1719112345678,
    "location": { "lat": 12.9716, "lng": 77.5946 },
    "sensors": {
      "accelerometer": { "x": 0.5, "y": 0.3, "z": 9.8 },
      "gyroscope": { "x": 0.1, "y": 0.2, "z": 0.0 },
      "speed": 45.5
    }
  }
}
```

**Response**:
```json
{
  "isPothole": true,
  "confidence": 85.5,
  "severity": "medium",
  "location": { "lat": 12.9716, "lng": 77.5946 },
  "analysisTimestamp": 1719112346000,
  "modelVersion": "v2.1.0",
  "features": {
    "vibrationScore": 0.82,
    "tiltScore": 0.65,
    "speedAnomalyScore": 0.45
  }
}
```

---

### **3. Authority Notification API**

#### **Endpoint**: `POST /api/v1/tickets`
**Purpose**: Create ticket and notify authorities

**Request**:
```json
{
  "pothole": {
    "id": "POT-123456",
    "location": {
      "lat": 12.9716,
      "lng": 77.5946,
      "address": "MG Road, Bangalore"
    },
    "severity": "medium",
    "confidence": 85.5,
    "detectedAt": 1719112345678,
    "detectedBy": "V-HM-123"
  },
  "priority": "high",
  "images": []
}
```

**Response**:
```json
{
  "success": true,
  "ticketId": "TICKET-BLR-1719112345678-A3F9",
  "ticketStatus": "submitted",
  "estimatedResponseTime": 48,
  "assignedTo": "Zone-3-Maintenance",
  "message": "Ticket created successfully"
}
```

---

### **4. Vehicle Tracking API**

#### **Endpoint**: `GET /api/v1/vehicles/active`
**Purpose**: Get list of active vehicles

**Response**:
```json
{
  "vehicles": [
    {
      "vehicleId": "V-HM-123",
      "location": { "lat": 12.9716, "lng": 77.5946 },
      "heading": 45,
      "speed": 45.5,
      "timestamp": 1719112345678,
      "status": "active"
    }
  ],
  "totalCount": 1
}
```

---

## 🔐 Authentication & Security

### **API Key Management**
```typescript
// Store in .env file (never commit to git)
VITE_CONFLUENT_API_KEY=your-key
VITE_CONFLUENT_API_SECRET=your-secret
VITE_ML_API_KEY=your-ml-key
VITE_AUTHORITY_API_KEY=your-authority-key
```

### **CORS Configuration**
Backend APIs must allow requests from your UI domain:
```
Access-Control-Allow-Origin: https://your-ui-domain.com
Access-Control-Allow-Methods: GET, POST, PUT, DELETE
Access-Control-Allow-Headers: Content-Type, Authorization
```

---

## 🧪 Testing Strategy

### **1. Mock Server for Development**
Create: `src/mocks/mockServer.ts`

```typescript
import { setupWorker, rest } from 'msw';

export const worker = setupWorker(
  rest.post('/api/v1/analyze', (req, res, ctx) => {
    return res(
      ctx.json({
        isPothole: true,
        confidence: 85.5,
        severity: 'medium',
        // ... mock response
      })
    );
  }),
  
  rest.post('/api/v1/tickets', (req, res, ctx) => {
    return res(
      ctx.json({
        success: true,
        ticketId: `TICKET-BLR-${Date.now()}-${Math.random().toString(36).substr(2, 4).toUpperCase()}`,
        ticketStatus: 'submitted',
      })
    );
  })
);
```

### **2. Environment Switching**
```bash
# Development (Simulation)
npm run dev

# Staging (Mock APIs)
VITE_MODE=staging npm run dev

# Production (Real APIs)
VITE_MODE=production npm run build
```

---

## 📊 Data Flow Diagram

```
┌─────────────────┐
│  Real Vehicles  │
│   (On Road)     │
└────────┬────────┘
         │ Sensor Data
         ▼
┌─────────────────┐
│ Confluent Cloud │
│  (Kafka Topic)  │
└────────┬────────┘
         │ Stream
         ▼
┌─────────────────┐      ┌──────────────┐
│   UI Frontend   │◄─────┤  WebSocket   │
│  (This App)     │      │  Connection  │
└────────┬────────┘      └──────────────┘
         │ POST /analyze
         ▼
┌─────────────────┐
│   ML Service    │
│  (Python/API)   │
└────────┬────────┘
         │ Detection Result
         ▼
┌─────────────────┐
│   UI Frontend   │
│  (Update Map)   │
└────────┬────────┘
         │ POST /tickets
         ▼
┌─────────────────┐
│  Authority API  │
│ (Govt System)   │
└─────────────────┘
```

---

## 🚀 Deployment Checklist

### **Before Going Live**

- [ ] Set all environment variables in production
- [ ] Test Confluent Cloud connection
- [ ] Verify ML API endpoint is accessible
- [ ] Test authority notification API
- [ ] Configure CORS on all backend services
- [ ] Set up error logging (Sentry, LogRocket)
- [ ] Enable rate limiting on API calls
- [ ] Set up monitoring dashboards
- [ ] Test with real vehicle data (small scale)
- [ ] Prepare rollback plan

### **Environment Files**

**Development (.env.development)**:
```env
VITE_MODE=simulation
```

**Staging (.env.staging)**:
```env
VITE_MODE=staging
VITE_CONFLUENT_ENDPOINT=https://staging-confluent.com
VITE_ML_API_ENDPOINT=https://staging-ml.com
VITE_AUTHORITY_API_ENDPOINT=https://staging-authority.com
```

**Production (.env.production)**:
```env
VITE_MODE=production
VITE_CONFLUENT_ENDPOINT=https://prod-confluent.com
VITE_ML_API_ENDPOINT=https://prod-ml.com
VITE_AUTHORITY_API_ENDPOINT=https://prod-authority.com
```

---

## 📝 Migration Steps

### **Phase 1: Preparation (Week 1)**
1. Set up backend APIs
2. Configure Confluent Cloud
3. Deploy ML model as API
4. Create mock servers for testing

### **Phase 2: Integration (Week 2)**
1. Implement real service classes
2. Add service factory pattern
3. Update useSimulation hook
4. Test with mock data

### **Phase 3: Testing (Week 3)**
1. Integration testing with staging APIs
2. Load testing with multiple vehicles
3. End-to-end testing
4. Performance optimization

### **Phase 4: Deployment (Week 4)**
1. Deploy to staging environment
2. User acceptance testing
3. Deploy to production
4. Monitor and iterate

---

## 🆘 Troubleshooting

### **Common Issues**

**1. WebSocket Connection Failed**
- Check CORS configuration
- Verify API keys are correct
- Ensure WebSocket endpoint is accessible

**2. ML API Timeout**
- Increase timeout in fetch calls
- Check ML service health
- Implement retry logic

**3. No Vehicle Data Appearing**
- Verify Confluent topic has data
- Check consumer group configuration
- Validate data format matches expected schema

**4. Tickets Not Creating**
- Check authority API credentials
- Verify request payload format
- Check API rate limits

---

## 📞 Support Contacts

- **Confluent Cloud**: support@confluent.io
- **ML Team**: ml-team@hazardmesh.app
- **Authority API**: bangalore-roads-api@gov.in
- **DevOps**: devops@hazardmesh.app

---

**Ready for Production! 🎉**