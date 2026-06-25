export interface Vehicle {
  id: string;
  position: { lat: number; lng: number };
  speed: number;
  route: { lat: number; lng: number }[];
  currentRouteIndex: number;
  isActive: boolean;
  color?: string;
  lastSensorEmission?: number;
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
