# HazardMesh UI - Implementation Plan

## Project Timeline

**Total Estimated Time**: 8-12 hours
**Recommended Approach**: Iterative development with testing at each stage

## Phase 1: Project Setup (1 hour)

### Step 1.1: Initialize React Project
```bash
npm create vite@latest hazardmesh-ui -- --template react-ts
cd hazardmesh-ui
```

### Step 1.2: Install Dependencies
```bash
# Core dependencies
npm install react-leaflet leaflet
npm install framer-motion
npm install recharts
npm install lucide-react

# Development dependencies
npm install -D @types/leaflet
npm install -D tailwindcss postcss autoprefixer
npm install -D @tailwindcss/forms
```

### Step 1.3: Configure Tailwind CSS
```bash
npx tailwindcss init -p
```

Update `tailwind.config.js`:
```javascript
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'brand-blue': '#003478',
        'electric-blue': '#00B0FF',
      }
    },
  },
  plugins: [],
}
```

### Step 1.4: Project Structure
```bash
mkdir -p src/{components/{Map,FlowDiagram,Dashboard,Controls,Layout},services,hooks,types,utils}
```

**Deliverable**: Working React + TypeScript + Tailwind setup

---

## Phase 2: Core Types & Utilities (1 hour)

### Step 2.1: Define TypeScript Types

**File**: `src/types/vehicle.ts`
```typescript
export interface Vehicle {
  id: string;
  position: { lat: number; lng: number };
  speed: number;
  route: { lat: number; lng: number }[];
  currentRouteIndex: number;
  isActive: boolean;
}

export interface SensorData {
  vehicleId: string;
  timestamp: number;
  location: { lat: number; lng: number };
  speed: number;
  vibration: number;
  accelerometer: { x: number; y: number; z: number };
  gyroscope: { pitch: number; roll: number; yaw: number };
}
```

**File**: `src/types/pothole.ts`
```typescript
export interface Pothole {
  id: string;
  location: { lat: number; lng: number };
  detectedAt: number;
  confidence: number;
  severity: 'low' | 'medium' | 'high';
  reportedBy: string[];
  notificationSent: boolean;
}
```

**File**: `src/types/simulation.ts`
```typescript
export interface SimulationState {
  isRunning: boolean;
  isPaused: boolean;
  speed: number;
  vehicles: Vehicle[];
  potholes: Pothole[];
  statistics: Statistics;
}

export interface Statistics {
  activeVehicles: number;
  totalSensorData: number;
  potholesDetected: number;
  notificationsSent: number;
  detectionAccuracy: number;
  averageResponseTime: number;
}
```

### Step 2.2: Bangalore Data

**File**: `src/utils/bangaloreData.ts`
```typescript
export const BANGALORE_CENTER = {
  lat: 12.9716,
  lng: 77.5946
};

export const BANGALORE_BOUNDS = {
  north: 13.1500,
  south: 12.7500,
  east: 77.8500,
  west: 77.3500
};

export const SAMPLE_ROUTES = [
  // Outer Ring Road
  [
    { lat: 12.9165, lng: 77.6229 },
    { lat: 12.9352, lng: 77.6245 },
    { lat: 12.9591, lng: 77.6974 },
  ],
  // Inner Ring Road
  [
    { lat: 12.9716, lng: 77.5946 },
    { lat: 12.9716, lng: 77.6412 },
    { lat: 12.9352, lng: 77.6245 },
  ],
  // Whitefield Route
  [
    { lat: 12.9698, lng: 77.7499 },
    { lat: 12.9591, lng: 77.6974 },
    { lat: 12.9352, lng: 77.6245 },
  ],
];

export const POTHOLE_HOTSPOTS = [
  { name: "Silk Board Junction", lat: 12.9165, lng: 77.6229 },
  { name: "Marathahalli Bridge", lat: 12.9591, lng: 77.6974 },
  { name: "Outer Ring Road", lat: 12.9352, lng: 77.6245 },
  { name: "Whitefield Main Road", lat: 12.9698, lng: 77.7499 },
  { name: "Electronic City", lat: 12.8456, lng: 77.6603 },
  { name: "Hebbal Flyover", lat: 13.0358, lng: 77.5970 },
  { name: "Koramangala", lat: 12.9352, lng: 77.6245 },
  { name: "Indiranagar", lat: 12.9716, lng: 77.6412 },
];
```

**Deliverable**: Complete type definitions and Bangalore data

---

## Phase 3: Simulation Services (2 hours)

### Step 3.1: Vehicle Simulator

**File**: `src/services/vehicleSimulator.ts`
```typescript
import { Vehicle } from '../types/vehicle';
import { SAMPLE_ROUTES } from '../utils/bangaloreData';

export class VehicleSimulator {
  private vehicles: Map<string, Vehicle> = new Map();
  
  createVehicle(): Vehicle {
    const id = `HM-BLR-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
    const route = SAMPLE_ROUTES[Math.floor(Math.random() * SAMPLE_ROUTES.length)];
    
    const vehicle: Vehicle = {
      id,
      position: route[0],
      speed: 30 + Math.random() * 30, // 30-60 km/h
      route,
      currentRouteIndex: 0,
      isActive: true,
    };
    
    this.vehicles.set(id, vehicle);
    return vehicle;
  }
  
  updateVehiclePosition(vehicleId: string, deltaTime: number): Vehicle | null {
    const vehicle = this.vehicles.get(vehicleId);
    if (!vehicle || !vehicle.isActive) return null;
    
    // Calculate movement based on speed and time
    const distancePerMs = (vehicle.speed * 1000) / (60 * 60 * 1000); // km/h to km/ms
    const distance = distancePerMs * deltaTime;
    
    // Move vehicle along route
    // ... implementation details
    
    return vehicle;
  }
  
  removeVehicle(vehicleId: string): void {
    this.vehicles.delete(vehicleId);
  }
  
  getAllVehicles(): Vehicle[] {
    return Array.from(this.vehicles.values());
  }
}
```

### Step 3.2: Sensor Data Generator

**File**: `src/services/sensorDataGenerator.ts`
```typescript
import { SensorData, Vehicle } from '../types/vehicle';

export class SensorDataGenerator {
  generateSensorData(vehicle: Vehicle, nearPothole: boolean = false): SensorData {
    const baseVibration = 20 + Math.random() * 30;
    const vibration = nearPothole 
      ? baseVibration + 40 + Math.random() * 20 
      : baseVibration;
    
    return {
      vehicleId: vehicle.id,
      timestamp: Date.now(),
      location: vehicle.position,
      speed: vehicle.speed,
      vibration,
      accelerometer: {
        x: (Math.random() - 0.5) * 2,
        y: nearPothole ? -3 - Math.random() * 2 : (Math.random() - 0.5) * 2,
        z: 9.8 + (Math.random() - 0.5) * 0.5,
      },
      gyroscope: {
        pitch: (Math.random() - 0.5) * 2,
        roll: (Math.random() - 0.5) * 2,
        yaw: (Math.random() - 0.5) * 2,
      },
    };
  }
}
```

### Step 3.3: ML Model Simulator

**File**: `src/services/mlModelSimulator.ts`
```typescript
import { SensorData } from '../types/vehicle';
import { Pothole } from '../types/pothole';

export class MLModelSimulator {
  private detectionThreshold = 70;
  
  analyzeSensorData(sensorData: SensorData): { 
    isPothole: boolean; 
    confidence: number;
    severity: 'low' | 'medium' | 'high';
  } {
    const { vibration, speed, accelerometer } = sensorData;
    
    // Detection logic
    const vibrationScore = vibration / 100;
    const speedScore = speed < 40 ? 1 : 0.5;
    const accelScore = Math.abs(accelerometer.y) > 2 ? 1 : 0.5;
    
    const confidence = (vibrationScore * 0.5 + speedScore * 0.3 + accelScore * 0.2) * 100;
    const isPothole = confidence > this.detectionThreshold;
    
    let severity: 'low' | 'medium' | 'high' = 'low';
    if (confidence > 85) severity = 'high';
    else if (confidence > 75) severity = 'medium';
    
    return { isPothole, confidence, severity };
  }
  
  createPotholeDetection(
    sensorData: SensorData, 
    confidence: number, 
    severity: 'low' | 'medium' | 'high'
  ): Pothole {
    return {
      id: `POTHOLE-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      location: sensorData.location,
      detectedAt: sensorData.timestamp,
      confidence,
      severity,
      reportedBy: [sensorData.vehicleId],
      notificationSent: false,
    };
  }
}
```

### Step 3.4: Agent Notifier

**File**: `src/services/agentNotifier.ts`
```typescript
import { Pothole } from '../types/pothole';

export class AgentNotifier {
  async sendNotification(pothole: Pothole): Promise<boolean> {
    // Simulate API call delay
    await new Promise(resolve => setTimeout(resolve, 500));
    
    console.log('Notification sent to authorities:', {
      location: pothole.location,
      severity: pothole.severity,
      confidence: pothole.confidence,
      timestamp: new Date(pothole.detectedAt).toISOString(),
    });
    
    return true;
  }
}
```

**Deliverable**: Complete simulation engine with all services

---

## Phase 4: React Hooks (1.5 hours)

### Step 4.1: Main Simulation Hook

**File**: `src/hooks/useSimulation.ts`
```typescript
import { useState, useEffect, useCallback } from 'react';
import { SimulationState } from '../types/simulation';
import { VehicleSimulator } from '../services/vehicleSimulator';
import { SensorDataGenerator } from '../services/sensorDataGenerator';
import { MLModelSimulator } from '../services/mlModelSimulator';
import { AgentNotifier } from '../services/agentNotifier';

export const useSimulation = () => {
  const [state, setState] = useState<SimulationState>({
    isRunning: false,
    isPaused: false,
    speed: 1,
    vehicles: [],
    potholes: [],
    statistics: {
      activeVehicles: 0,
      totalSensorData: 0,
      potholesDetected: 0,
      notificationsSent: 0,
      detectionAccuracy: 92,
      averageResponseTime: 1500,
    },
  });
  
  const startSimulation = useCallback(() => {
    setState(prev => ({ ...prev, isRunning: true, isPaused: false }));
  }, []);
  
  const stopSimulation = useCallback(() => {
    setState(prev => ({ ...prev, isRunning: false, isPaused: false }));
  }, []);
  
  const pauseSimulation = useCallback(() => {
    setState(prev => ({ ...prev, isPaused: !prev.isPaused }));
  }, []);
  
  const setSpeed = useCallback((speed: number) => {
    setState(prev => ({ ...prev, speed }));
  }, []);
  
  // Simulation loop
  useEffect(() => {
    if (!state.isRunning || state.isPaused) return;
    
    const interval = setInterval(() => {
      // Update vehicles, generate sensor data, detect potholes
      // ... implementation
    }, 100 / state.speed);
    
    return () => clearInterval(interval);
  }, [state.isRunning, state.isPaused, state.speed]);
  
  return {
    state,
    startSimulation,
    stopSimulation,
    pauseSimulation,
    setSpeed,
  };
};
```

**Deliverable**: Custom hooks for simulation management

---

## Phase 5: UI Components (3 hours)

### Step 5.1: Map Component

**File**: `src/components/Map/MapContainer.tsx`
```typescript
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import { BANGALORE_CENTER } from '../../utils/bangaloreData';
import 'leaflet/dist/leaflet.css';

export const MapView = ({ vehicles, potholes }) => {
  return (
    <MapContainer
      center={[BANGALORE_CENTER.lat, BANGALORE_CENTER.lng]}
      zoom={12}
      style={{ height: '100%', width: '100%' }}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; OpenStreetMap contributors'
      />
      
      {vehicles.map(vehicle => (
        <VehicleMarker key={vehicle.id} vehicle={vehicle} />
      ))}
      
      {potholes.map(pothole => (
        <PotholeMarker key={pothole.id} pothole={pothole} />
      ))}
    </MapContainer>
  );
};
```

### Step 5.2: Flow Diagram

**File**: `src/components/FlowDiagram/FlowVisualization.tsx`
```typescript
import { motion } from 'framer-motion';

export const FlowVisualization = ({ activeStage }) => {
  const stages = [
    { id: 'sensor', label: 'Vehicle Sensors', icon: '🚗' },
    { id: 'confluent', label: 'Confluent Cloud', icon: '☁️' },
    { id: 'ml', label: 'ML Model', icon: '🤖' },
    { id: 'agent', label: 'Agent System', icon: '📡' },
    { id: 'authority', label: 'Authorities', icon: '🏛️' },
  ];
  
  return (
    <div className="flex items-center justify-between p-6">
      {stages.map((stage, index) => (
        <div key={stage.id}>
          <FlowNode stage={stage} isActive={activeStage === stage.id} />
          {index < stages.length - 1 && <DataStream />}
        </div>
      ))}
    </div>
  );
};
```

### Step 5.3: Statistics Dashboard

**File**: `src/components/Dashboard/StatisticsPanel.tsx`
```typescript
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';

export const StatisticsPanel = ({ statistics }) => {
  return (
    <div className="grid grid-cols-2 gap-4 p-6">
      <MetricCard 
        title="Active Vehicles" 
        value={statistics.activeVehicles}
        icon="🚗"
      />
      <MetricCard 
        title="Potholes Detected" 
        value={statistics.potholesDetected}
        icon="⚠️"
      />
      <MetricCard 
        title="Detection Accuracy" 
        value={`${statistics.detectionAccuracy}%`}
        icon="🎯"
      />
      <MetricCard 
        title="Avg Response Time" 
        value={`${statistics.averageResponseTime}ms`}
        icon="⚡"
      />
      
      <div className="col-span-2">
        <LineChart width={400} height={200} data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" />
          <YAxis />
          <Tooltip />
          <Line type="monotone" dataKey="detections" stroke="#00B0FF" />
        </LineChart>
      </div>
    </div>
  );
};
```

### Step 5.4: Simulation Controls

**File**: `src/components/Controls/SimulationControls.tsx`
```typescript
import { Play, Pause, Square, Plus, Minus } from 'lucide-react';

export const SimulationControls = ({ 
  isRunning, 
  isPaused, 
  speed,
  onStart,
  onStop,
  onPause,
  onSpeedChange,
  onAddVehicle,
}) => {
  return (
    <div className="p-6 space-y-4">
      <div className="flex gap-2">
        {!isRunning ? (
          <button onClick={onStart} className="btn-primary">
            <Play size={20} /> Start
          </button>
        ) : (
          <>
            <button onClick={onPause} className="btn-secondary">
              <Pause size={20} /> {isPaused ? 'Resume' : 'Pause'}
            </button>
            <button onClick={onStop} className="btn-danger">
              <Square size={20} /> Stop
            </button>
          </>
        )}
      </div>
      
      <div>
        <label>Speed: {speed}x</label>
        <input 
          type="range" 
          min="1" 
          max="10" 
          value={speed}
          onChange={(e) => onSpeedChange(Number(e.target.value))}
        />
      </div>
      
      <button onClick={onAddVehicle} className="btn-secondary">
        <Plus size={20} /> Add Vehicle
      </button>
    </div>
  );
};
```

**Deliverable**: Complete UI component library

---

## Phase 6: Integration & Layout (1.5 hours)

### Step 6.1: Main App Component

**File**: `src/App.tsx`
```typescript
import { useSimulation } from './hooks/useSimulation';
import { MapView } from './components/Map/MapContainer';
import { FlowVisualization } from './components/FlowDiagram/FlowVisualization';
import { StatisticsPanel } from './components/Dashboard/StatisticsPanel';
import { SimulationControls } from './components/Controls/SimulationControls';

function App() {
  const { state, startSimulation, stopSimulation, pauseSimulation, setSpeed } = useSimulation();
  
  return (
    <div className="h-screen bg-gray-900 text-white">
      <header className="bg-brand-blue p-4">
        <h1 className="text-2xl font-bold">HazardMesh</h1>
        <p className="text-sm">Real-time Pothole Detection System</p>
      </header>
      
      <div className="grid grid-cols-2 grid-rows-2 gap-4 p-4 h-[calc(100vh-80px)]">
        <div className="bg-gray-800 rounded-lg overflow-hidden">
          <MapView vehicles={state.vehicles} potholes={state.potholes} />
        </div>
        
        <div className="bg-gray-800 rounded-lg">
          <FlowVisualization activeStage="sensor" />
        </div>
        
        <div className="bg-gray-800 rounded-lg">
          <StatisticsPanel statistics={state.statistics} />
        </div>
        
        <div className="bg-gray-800 rounded-lg">
          <SimulationControls
            isRunning={state.isRunning}
            isPaused={state.isPaused}
            speed={state.speed}
            onStart={startSimulation}
            onStop={stopSimulation}
            onPause={pauseSimulation}
            onSpeedChange={setSpeed}
          />
        </div>
      </div>
    </div>
  );
}

export default App;
```

**Deliverable**: Fully integrated application

---

## Phase 7: Testing & Refinement (1 hour)

### Testing Checklist
- [ ] Simulation starts and stops correctly
- [ ] Vehicles move smoothly on map
- [ ] Potholes are detected and marked
- [ ] Statistics update in real-time
- [ ] Flow diagram animates correctly
- [ ] Speed control works
- [ ] Add/remove vehicles works
- [ ] Responsive layout on different screens
- [ ] No console errors
- [ ] Performance is smooth (60 FPS)

### Refinements
- Add loading states
- Improve animations
- Add error handling
- Optimize performance
- Add tooltips and help text
- Polish UI/UX

**Deliverable**: Production-ready application

---

## Phase 8: Documentation (30 minutes)

### Create README.md
- Installation instructions
- Running the app
- Features overview
- Technology stack
- Demo scenarios
- Troubleshooting

**Deliverable**: Complete documentation

---

## Development Tips

### Best Practices
1. **Commit Often**: Commit after each phase
2. **Test Incrementally**: Test each component as you build
3. **Use TypeScript**: Leverage type safety
4. **Component Isolation**: Build components independently
5. **Performance**: Use React.memo and useMemo where needed

### Common Pitfalls to Avoid
1. Don't load too many vehicles at once (start with 5-10)
2. Throttle map updates to avoid performance issues
3. Clean up intervals and timeouts properly
4. Handle edge cases (empty states, errors)
5. Test on different screen sizes

### Debugging Tools
- React DevTools
- Browser Performance Monitor
- Console logging for simulation events
- Network tab for any API calls

---

## Success Criteria

✅ Application runs without errors
✅ Simulation is smooth and realistic
✅ All four panels display correctly
✅ Controls work as expected
✅ Potholes are detected and displayed
✅ Statistics update in real-time
✅ Flow diagram shows data movement
✅ Demo is impressive and engaging

---

## Next Steps After Implementation

1. **Deploy**: Host on Vercel or Netlify
2. **Share**: Create demo video
3. **Iterate**: Gather feedback and improve
4. **Scale**: Add more features based on feedback
5. **Integrate**: Connect to real Confluent Cloud (optional)

---

**Ready to build? Let's switch to Code mode and start implementing!**