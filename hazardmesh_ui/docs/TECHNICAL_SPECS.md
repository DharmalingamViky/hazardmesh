# HazardMesh UI - Technical Specifications

## System Requirements

### Development Environment
- **Node.js**: v18.0.0 or higher
- **npm**: v9.0.0 or higher
- **Browser**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **OS**: Windows 10+, macOS 10.15+, Linux (Ubuntu 20.04+)

### Runtime Requirements
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Internet**: Required for map tiles and initial setup
- **Screen Resolution**: 1280x720 minimum (1920x1080 recommended)

---

## Technology Stack Details

### Frontend Framework
```json
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "typescript": "^5.0.0"
}
```

### Build Tool
```json
{
  "vite": "^5.0.0",
  "@vitejs/plugin-react": "^4.0.0"
}
```

### Mapping Libraries
```json
{
  "leaflet": "^1.9.4",
  "react-leaflet": "^4.2.1",
  "@types/leaflet": "^1.9.8"
}
```

### UI & Styling
```json
{
  "tailwindcss": "^3.4.0",
  "autoprefixer": "^10.4.16",
  "postcss": "^8.4.32",
  "framer-motion": "^10.16.16"
}
```

### Data Visualization
```json
{
  "recharts": "^2.10.3"
}
```

### Icons
```json
{
  "lucide-react": "^0.294.0"
}
```

---

## Data Models

### Vehicle Data Model
```typescript
interface Vehicle {
  id: string;                    // Unique identifier (e.g., "HM-BLR-12345")
  position: {
    lat: number;                 // Latitude (-90 to 90)
    lng: number;                 // Longitude (-180 to 180)
  };
  speed: number;                 // Speed in km/h (0-120)
  route: Array<{                 // Predefined route waypoints
    lat: number;
    lng: number;
  }>;
  currentRouteIndex: number;     // Current position in route (0-based)
  isActive: boolean;             // Whether vehicle is active in simulation
  color?: string;                // Optional marker color
  lastSensorEmission?: number;   // Timestamp of last sensor data
}
```

### Sensor Data Model
```typescript
interface SensorData {
  vehicleId: string;             // Reference to vehicle
  timestamp: number;             // Unix timestamp in milliseconds
  location: {
    lat: number;
    lng: number;
  };
  speed: number;                 // Current speed in km/h
  vibration: number;             // Vibration level (0-100 scale)
  accelerometer: {
    x: number;                   // X-axis acceleration (m/s²)
    y: number;                   // Y-axis acceleration (m/s²)
    z: number;                   // Z-axis acceleration (m/s²)
  };
  gyroscope: {
    pitch: number;               // Pitch rotation (degrees)
    roll: number;                // Roll rotation (degrees)
    yaw: number;                 // Yaw rotation (degrees)
  };
}
```

### Pothole Data Model
```typescript
interface Pothole {
  id: string;                    // Unique identifier
  location: {
    lat: number;
    lng: number;
  };
  detectedAt: number;            // Unix timestamp
  confidence: number;            // ML confidence score (0-100)
  severity: 'low' | 'medium' | 'high';  // Severity classification
  reportedBy: string[];          // Array of vehicle IDs that detected it
  notificationSent: boolean;     // Whether authorities were notified
  notificationTimestamp?: number; // When notification was sent
}
```

### Simulation State Model
```typescript
interface SimulationState {
  isRunning: boolean;            // Whether simulation is active
  isPaused: boolean;             // Whether simulation is paused
  speed: number;                 // Speed multiplier (1-10)
  startTime?: number;            // When simulation started
  vehicles: Vehicle[];           // Array of active vehicles
  potholes: Pothole[];          // Array of detected potholes
  statistics: Statistics;        // Real-time statistics
  sensorDataHistory: SensorData[]; // Recent sensor data (last 100)
  activityLog: ActivityLogEntry[]; // Recent events
}
```

### Statistics Model
```typescript
interface Statistics {
  activeVehicles: number;        // Current active vehicles
  totalSensorData: number;       // Total sensor readings collected
  potholesDetected: number;      // Total potholes detected
  notificationsSent: number;     // Total notifications sent
  detectionAccuracy: number;     // ML model accuracy (0-100)
  averageResponseTime: number;   // Avg time from detection to notification (ms)
  uptime: number;                // Simulation uptime in seconds
  dataProcessingRate: number;    // Sensor data points per second
}
```

### Activity Log Entry Model
```typescript
interface ActivityLogEntry {
  id: string;
  timestamp: number;
  type: 'vehicle_added' | 'vehicle_removed' | 'pothole_detected' | 
        'notification_sent' | 'simulation_started' | 'simulation_stopped';
  message: string;
  data?: any;                    // Optional additional data
}
```

---

## API Specifications

### Simulation Service API

#### VehicleSimulator
```typescript
class VehicleSimulator {
  // Create a new vehicle with random route
  createVehicle(): Vehicle;
  
  // Update vehicle position based on time delta
  updateVehiclePosition(vehicleId: string, deltaTime: number): Vehicle | null;
  
  // Remove vehicle from simulation
  removeVehicle(vehicleId: string): void;
  
  // Get all active vehicles
  getAllVehicles(): Vehicle[];
  
  // Check if vehicle is near a location
  isNearLocation(vehicleId: string, location: {lat: number, lng: number}, threshold: number): boolean;
}
```

#### SensorDataGenerator
```typescript
class SensorDataGenerator {
  // Generate sensor data for a vehicle
  generateSensorData(vehicle: Vehicle, nearPothole?: boolean): SensorData;
  
  // Generate anomalous data (for pothole simulation)
  generateAnomalousData(vehicle: Vehicle): SensorData;
  
  // Validate sensor data
  validateSensorData(data: SensorData): boolean;
}
```

#### MLModelSimulator
```typescript
class MLModelSimulator {
  // Analyze sensor data for pothole detection
  analyzeSensorData(sensorData: SensorData): {
    isPothole: boolean;
    confidence: number;
    severity: 'low' | 'medium' | 'high';
  };
  
  // Create pothole detection event
  createPotholeDetection(
    sensorData: SensorData,
    confidence: number,
    severity: 'low' | 'medium' | 'high'
  ): Pothole;
  
  // Update detection threshold
  setDetectionThreshold(threshold: number): void;
  
  // Get model statistics
  getModelStats(): {
    totalAnalyzed: number;
    totalDetected: number;
    accuracy: number;
  };
}
```

#### AgentNotifier
```typescript
class AgentNotifier {
  // Send notification to authorities
  async sendNotification(pothole: Pothole): Promise<boolean>;
  
  // Get notification history
  getNotificationHistory(): Array<{
    potholeId: string;
    timestamp: number;
    status: 'sent' | 'failed';
  }>;
  
  // Simulate notification delay
  setNotificationDelay(delayMs: number): void;
}
```

---

## Component Specifications

### MapContainer Component
```typescript
interface MapContainerProps {
  vehicles: Vehicle[];
  potholes: Pothole[];
  center?: { lat: number; lng: number };
  zoom?: number;
  onVehicleClick?: (vehicle: Vehicle) => void;
  onPotholeClick?: (pothole: Pothole) => void;
}
```

**Features**:
- Interactive map with zoom/pan
- Custom vehicle markers with rotation
- Pothole markers with severity colors
- Popup information on click
- Real-time position updates

### FlowVisualization Component
```typescript
interface FlowVisualizationProps {
  activeStage: 'sensor' | 'confluent' | 'ml' | 'agent' | 'authority';
  dataFlowActive: boolean;
  statistics: {
    sensorDataCount: number;
    processingRate: number;
    detectionCount: number;
  };
}
```

**Features**:
- Animated data flow between stages
- Stage highlighting based on activity
- Real-time data counters
- Smooth transitions

### StatisticsPanel Component
```typescript
interface StatisticsPanelProps {
  statistics: Statistics;
  chartData: Array<{
    time: string;
    detections: number;
    vehicles: number;
  }>;
  showCharts?: boolean;
}
```

**Features**:
- Metric cards with icons
- Real-time line charts
- Trend indicators
- Activity log

### SimulationControls Component
```typescript
interface SimulationControlsProps {
  isRunning: boolean;
  isPaused: boolean;
  speed: number;
  vehicleCount: number;
  onStart: () => void;
  onStop: () => void;
  onPause: () => void;
  onSpeedChange: (speed: number) => void;
  onAddVehicle: () => void;
  onRemoveVehicle: () => void;
  onReset: () => void;
}
```

**Features**:
- Start/Stop/Pause buttons
- Speed slider (1x-10x)
- Vehicle management
- Reset functionality

---

## Performance Specifications

### Target Metrics
- **Initial Load Time**: < 2 seconds
- **Time to Interactive**: < 3 seconds
- **Frame Rate**: 60 FPS (minimum 30 FPS)
- **Memory Usage**: < 200 MB
- **CPU Usage**: < 30% (single core)
- **Bundle Size**: < 500 KB (gzipped)

### Optimization Strategies

#### 1. Component Optimization
```typescript
// Use React.memo for expensive components
export const MapView = React.memo(({ vehicles, potholes }) => {
  // Component implementation
});

// Use useMemo for expensive calculations
const sortedPotholes = useMemo(() => {
  return potholes.sort((a, b) => b.confidence - a.confidence);
}, [potholes]);

// Use useCallback for event handlers
const handleVehicleClick = useCallback((vehicle: Vehicle) => {
  console.log('Vehicle clicked:', vehicle.id);
}, []);
```

#### 2. Rendering Optimization
```typescript
// Limit map marker updates
const throttledUpdateMarkers = useThrottle(updateMarkers, 100);

// Virtual rendering for large lists
const visibleVehicles = vehicles.filter(v => isInViewport(v.position));

// Batch state updates
setState(prev => ({
  ...prev,
  vehicles: newVehicles,
  statistics: newStats,
}));
```

#### 3. Data Management
```typescript
// Limit history size
const MAX_SENSOR_DATA_HISTORY = 100;
const MAX_ACTIVITY_LOG_SIZE = 50;

// Clean up old data
if (sensorDataHistory.length > MAX_SENSOR_DATA_HISTORY) {
  sensorDataHistory.shift();
}
```

---

## Animation Specifications

### Vehicle Movement
- **Update Frequency**: 100ms (10 FPS)
- **Interpolation**: Linear interpolation between waypoints
- **Rotation**: Smooth rotation based on direction
- **Speed**: Proportional to vehicle speed value

### Data Flow Animation
- **Particle Speed**: 2 seconds from source to destination
- **Particle Size**: 8px diameter
- **Particle Color**: Electric blue (#00B0FF)
- **Trail Effect**: Fade out over 500ms

### Pothole Detection Animation
- **Pulse Effect**: 3 pulses over 1.5 seconds
- **Scale**: 1.0 → 1.3 → 1.0
- **Opacity**: 1.0 → 0.5 → 1.0
- **Color**: Severity-based (green/yellow/red)

### UI Transitions
- **Duration**: 300ms
- **Easing**: ease-in-out
- **Properties**: opacity, transform, color

---

## Configuration

### Environment Variables
```bash
# Map Configuration
VITE_MAP_CENTER_LAT=12.9716
VITE_MAP_CENTER_LNG=77.5946
VITE_MAP_DEFAULT_ZOOM=12

# Simulation Configuration
VITE_SIMULATION_SPEED=1
VITE_MAX_VEHICLES=50
VITE_SENSOR_EMISSION_INTERVAL=500
VITE_DETECTION_THRESHOLD=70

# Performance Configuration
VITE_UPDATE_INTERVAL=100
VITE_MAX_HISTORY_SIZE=100
```

### Runtime Configuration
```typescript
export const CONFIG = {
  map: {
    center: { lat: 12.9716, lng: 77.5946 },
    zoom: 12,
    maxZoom: 18,
    minZoom: 10,
  },
  simulation: {
    defaultSpeed: 1,
    maxSpeed: 10,
    maxVehicles: 50,
    sensorEmissionInterval: 500,
    vehicleUpdateInterval: 100,
  },
  detection: {
    threshold: 70,
    minConfidence: 60,
    proximityThreshold: 0.001, // ~100 meters
  },
  performance: {
    maxHistorySize: 100,
    maxActivityLogSize: 50,
    throttleDelay: 100,
  },
};
```

---

## Testing Specifications

### Unit Tests
- Vehicle simulator logic
- Sensor data generation
- ML model detection algorithm
- Utility functions

### Integration Tests
- Simulation flow end-to-end
- Component interactions
- State management
- Event handling

### Performance Tests
- Load testing with 50 vehicles
- Memory leak detection
- Frame rate monitoring
- Bundle size analysis

### Browser Compatibility
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

---

## Security Considerations

### Data Privacy
- No real vehicle data collected
- Simulated data only
- No external API calls (except map tiles)
- No user authentication required

### Content Security
- No inline scripts
- No eval() usage
- Sanitized user inputs
- HTTPS recommended for deployment

---

## Deployment Specifications

### Build Configuration
```bash
# Production build
npm run build

# Output directory
dist/

# Build artifacts
- index.html
- assets/
  - index-[hash].js
  - index-[hash].css
  - vendor-[hash].js
```

### Hosting Requirements
- Static file hosting
- HTTPS support
- Gzip compression
- CDN recommended

### Recommended Platforms
1. **Vercel** (recommended)
   - Automatic deployments
   - Edge network
   - Free tier available

2. **Netlify**
   - Continuous deployment
   - Form handling
   - Free tier available

3. **GitHub Pages**
   - Free hosting
   - Custom domain support
   - Simple setup

---

## Monitoring & Analytics

### Performance Monitoring
```typescript
// Track key metrics
const metrics = {
  fps: measureFPS(),
  memoryUsage: performance.memory?.usedJSHeapSize,
  vehicleCount: vehicles.length,
  potholeCount: potholes.length,
};

// Log performance issues
if (metrics.fps < 30) {
  console.warn('Low FPS detected:', metrics.fps);
}
```

### Error Tracking
```typescript
// Global error handler
window.addEventListener('error', (event) => {
  console.error('Application error:', event.error);
  // Send to error tracking service
});

// React error boundary
class ErrorBoundary extends React.Component {
  componentDidCatch(error, errorInfo) {
    console.error('React error:', error, errorInfo);
  }
}
```

---

## Future Enhancements

### Phase 2 Features
1. **Real Confluent Integration**
   - Connect to actual Confluent Cloud
   - Real-time data streaming
   - Schema registry integration

2. **Advanced ML Model**
   - TensorFlow.js integration
   - Real-time model inference
   - Model performance metrics

3. **Multi-city Support**
   - Delhi, Mumbai, Chennai, Kolkata
   - City-specific configurations
   - Regional data

4. **Historical Data**
   - Past detections database
   - Trend analysis
   - Heatmap visualization

5. **Mobile Application**
   - React Native version
   - Offline support
   - Push notifications

### Phase 3 Features
1. **Admin Dashboard**
   - User authentication
   - System configuration
   - Report generation

2. **API Integration**
   - RESTful API
   - WebSocket support
   - GraphQL endpoint

3. **Advanced Analytics**
   - Predictive maintenance
   - Route optimization
   - Cost analysis

---

## Conclusion

This technical specification provides a comprehensive blueprint for building the HazardMesh UI. Follow these specifications to ensure consistency, performance, and maintainability throughout the development process.