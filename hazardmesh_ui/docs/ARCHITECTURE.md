# HazardMesh UI - Architecture Documentation

## Project Overview

HazardMesh is a real-time pothole detection and reporting system that leverages vehicle sensor data, Confluent Cloud streaming, ML-based detection, and automated agent notifications to authorities.

This UI application simulates the complete end-to-end flow for demonstration purposes at the Confluent Cloud Hackathon.

## System Architecture

### High-Level Flow

```
Vehicle Sensors → Confluent Cloud → ML Model → Agent System → Authorities
```

### Detailed Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     HazardMesh UI                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────┐         ┌──────────────────┐            │
│  │   Map View       │         │  Flow Diagram    │            │
│  │  (Bangalore)     │         │  Visualization   │            │
│  │                  │         │                  │            │
│  │ • Vehicle Markers│         │ • Data Pipeline  │            │
│  │ • Pothole Pins   │         │ • Animated Flow  │            │
│  │ • Real-time Track│         │ • Status Nodes   │            │
│  └──────────────────┘         └──────────────────┘            │
│                                                                 │
│  ┌──────────────────┐         ┌──────────────────┐            │
│  │  Statistics      │         │  Simulation      │            │
│  │  Dashboard       │         │  Controls        │            │
│  │                  │         │                  │            │
│  │ • Metrics        │         │ • Start/Stop     │            │
│  │ • Charts         │         │ • Speed Control  │            │
│  │ • Activity Log   │         │ • Vehicle Mgmt   │            │
│  └──────────────────┘         └──────────────────┘            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Frontend Framework
- **React 18** with TypeScript for type safety
- **Vite** as build tool (faster than CRA)

### Key Libraries
- **react-leaflet** - Interactive maps (no API key needed)
- **leaflet** - Map rendering engine
- **tailwindcss** - Utility-first CSS framework
- **framer-motion** - Smooth animations
- **recharts** - Data visualization
- **lucide-react** - Modern icon library

### State Management
- React Context API for global state
- Custom hooks for simulation logic
- Local state for component-specific data

## Application Structure

```
hazardmesh_ui/
├── public/
│   └── assets/
│       ├── vehicle-icon.png
│       └── pothole-icon.png
├── src/
│   ├── components/
│   │   ├── Map/
│   │   │   ├── MapContainer.tsx
│   │   │   ├── VehicleMarker.tsx
│   │   │   ├── PotholeMarker.tsx
│   │   │   └── MapControls.tsx
│   │   ├── FlowDiagram/
│   │   │   ├── FlowVisualization.tsx
│   │   │   ├── FlowNode.tsx
│   │   │   └── DataStream.tsx
│   │   ├── Dashboard/
│   │   │   ├── StatisticsPanel.tsx
│   │   │   ├── MetricCard.tsx
│   │   │   └── ActivityLog.tsx
│   │   ├── Controls/
│   │   │   ├── SimulationControls.tsx
│   │   │   └── VehicleControls.tsx
│   │   └── Layout/
│   │       ├── Header.tsx
│   │       └── MainLayout.tsx
│   ├── services/
│   │   ├── vehicleSimulator.ts
│   │   ├── sensorDataGenerator.ts
│   │   ├── mlModelSimulator.ts
│   │   └── agentNotifier.ts
│   ├── hooks/
│   │   ├── useSimulation.ts
│   │   ├── useVehicles.ts
│   │   └── usePotholes.ts
│   ├── types/
│   │   ├── vehicle.ts
│   │   ├── pothole.ts
│   │   └── simulation.ts
│   ├── utils/
│   │   ├── bangaloreData.ts
│   │   └── helpers.ts
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## Core Components

### 1. Map Component (Bangalore)
**Location**: `src/components/Map/MapContainer.tsx`

**Features**:
- Centered on Bangalore (12.9716°N, 77.5946°E)
- Interactive zoom and pan
- Real-time vehicle tracking
- Pothole marker placement
- Custom markers with popups

**Data Flow**:
```
Vehicle Position Updates → Map State → Marker Rendering → UI Update
```

### 2. Flow Visualization
**Location**: `src/components/FlowDiagram/FlowVisualization.tsx`

**Pipeline Stages**:
1. **Vehicle Sensors** - Pulse animation when data emitted
2. **Confluent Cloud** - Streaming indicator with data count
3. **ML Model** - Processing animation during analysis
4. **Agent System** - Notification trigger animation
5. **Authorities** - Alert status indicator

**Animation Flow**:
```
Sensor Data → [Animated Packet] → Confluent → [Processing] → ML Model → 
[Detection] → Agent → [Notification] → Authorities
```

### 3. Statistics Dashboard
**Location**: `src/components/Dashboard/StatisticsPanel.tsx`

**Metrics Tracked**:
- Active Vehicles Count
- Total Sensor Data Points
- Potholes Detected
- Notifications Sent
- Detection Accuracy (%)
- Average Response Time (ms)
- System Uptime

**Visualization**:
- Real-time line charts
- Metric cards with trends
- Activity log with timestamps

### 4. Simulation Controls
**Location**: `src/components/Controls/SimulationControls.tsx`

**Control Options**:
- Start/Stop/Pause simulation
- Speed multiplier (1x, 2x, 5x, 10x)
- Add/Remove vehicles
- Reset simulation
- Auto-detect toggle
- Manual pothole trigger

## Simulation Logic

### Vehicle Simulator
**File**: `src/services/vehicleSimulator.ts`

**Functionality**:
- Generates random routes on Bangalore roads
- Simulates realistic vehicle movement
- Updates position every 100ms (adjustable)
- Emits sensor data at intervals

**Algorithm**:
```typescript
1. Initialize vehicle at random Bangalore location
2. Generate route waypoints
3. Move vehicle along route
4. Emit sensor data every 500ms
5. Update position on map
6. Repeat until simulation stops
```

### Sensor Data Generator
**File**: `src/services/sensorDataGenerator.ts`

**Data Points Generated**:
```typescript
{
  vehicleId: string,
  timestamp: number,
  location: { lat: number, lng: number },
  speed: number,           // km/h
  vibration: number,       // 0-100 scale
  accelerometer: {
    x: number,
    y: number,
    z: number
  },
  gyroscope: {
    pitch: number,
    roll: number,
    yaw: number
  }
}
```

### ML Model Simulator
**File**: `src/services/mlModelSimulator.ts`

**Detection Algorithm**:
```typescript
1. Receive sensor data stream
2. Calculate vibration threshold
3. Analyze accelerometer patterns
4. Check speed correlation
5. If threshold exceeded:
   - Generate confidence score
   - Create pothole detection event
   - Trigger agent notification
6. Return detection result
```

**Threshold Logic**:
- Vibration > 70 AND Speed < 40 km/h → High confidence
- Vibration > 60 AND Speed < 50 km/h → Medium confidence
- Multiple vehicles detect same location → Very high confidence

### Agent Notifier
**File**: `src/services/agentNotifier.ts`

**Notification Flow**:
```typescript
1. Receive pothole detection from ML model
2. Format notification payload
3. Simulate API call to authorities
4. Update notification status
5. Log activity
6. Update statistics
```

## Bangalore Data

### Map Center
- Latitude: 12.9716°N
- Longitude: 77.5946°E
- Zoom Level: 12

### Sample Pothole Locations
```typescript
[
  { name: "Silk Board Junction", lat: 12.9165, lng: 77.6229 },
  { name: "Marathahalli Bridge", lat: 12.9591, lng: 77.6974 },
  { name: "Outer Ring Road", lat: 12.9352, lng: 77.6245 },
  { name: "Whitefield Main Road", lat: 12.9698, lng: 77.7499 },
  { name: "Electronic City", lat: 12.8456, lng: 77.6603 },
  { name: "Hebbal Flyover", lat: 13.0358, lng: 77.5970 },
  { name: "Koramangala", lat: 12.9352, lng: 77.6245 },
  { name: "Indiranagar", lat: 12.9716, lng: 77.6412 }
]
```

### Vehicle Routes
Predefined routes covering major Bangalore roads:
- Outer Ring Road circuit
- Inner Ring Road circuit
- Whitefield to Electronic City
- Airport Road to Silk Board
- Hebbal to Koramangala

## Visual Design

### Color Scheme
- **Primary**: Brand Blue (#003478)
- **Secondary**: Electric Blue (#00B0FF)
- **Success**: Green (#4CAF50)
- **Warning**: Orange (#FF9800)
- **Danger**: Red (#F44336)
- **Background**: Dark (#1a1a1a)
- **Surface**: Dark Gray (#2d2d2d)
- **Text**: White (#ffffff)

### Layout
- **Grid System**: 2x2 responsive grid
- **Breakpoints**: 
  - Mobile: < 768px (stacked layout)
  - Tablet: 768px - 1024px (2 column)
  - Desktop: > 1024px (2x2 grid)

### Animations
- Vehicle movement: Smooth transitions
- Data flow: Particle animation
- Pothole detection: Pulse effect
- Notifications: Slide-in animation
- Charts: Animated updates

## Demo Scenarios

### Scenario 1: Quick Demo (30 seconds)
```
- Start with 3 vehicles
- Detect 2 potholes
- Show complete flow
- Display statistics
```

### Scenario 2: Full Demo (2 minutes)
```
- Start with 5 vehicles
- Add 5 more during demo
- Detect 5-7 potholes
- Show all features
- Demonstrate controls
```

### Scenario 3: Stress Test
```
- Start with 50 vehicles
- Continuous detection
- Performance metrics
- System stability
```

## Performance Considerations

### Optimization Strategies
1. **Memoization**: Use React.memo for expensive components
2. **Virtual Rendering**: Only render visible map markers
3. **Throttling**: Limit update frequency for animations
4. **Lazy Loading**: Code-split components
5. **Web Workers**: Offload heavy calculations

### Target Metrics
- Initial Load: < 2 seconds
- Frame Rate: 60 FPS
- Memory Usage: < 200 MB
- CPU Usage: < 30%

## Deployment

### Build Process
```bash
npm run build
```

### Hosting Options
- Vercel (recommended)
- Netlify
- GitHub Pages
- AWS S3 + CloudFront

### Environment Variables
```
VITE_MAP_CENTER_LAT=12.9716
VITE_MAP_CENTER_LNG=77.5946
VITE_SIMULATION_SPEED=1
```

## Future Enhancements

1. **Real Confluent Integration**: Connect to actual Confluent Cloud
2. **Live ML Model**: Integrate real ML model API
3. **Historical Data**: Show past detections
4. **Heatmap View**: Pothole density visualization
5. **Mobile App**: React Native version
6. **Multi-city Support**: Expand beyond Bangalore
7. **User Authentication**: Admin dashboard
8. **Export Reports**: PDF/CSV generation

## Conclusion

This architecture provides a comprehensive, scalable, and visually impressive demonstration of the HazardMesh system. The modular design allows for easy updates and real integration when moving from simulation to production.