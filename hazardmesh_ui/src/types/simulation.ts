import { Vehicle, SensorData } from './vehicle';
import { Pothole } from './pothole';

export interface SimulationState {
  isRunning: boolean;
  isPaused: boolean;
  speed: number;
  startTime?: number;
  vehicles: Vehicle[];
  potholes: Pothole[];
  statistics: Statistics;
  sensorDataHistory: SensorData[];
  activityLog: ActivityLogEntry[];
}

export interface Statistics {
  activeVehicles: number;
  totalSensorData: number;
  potholesDetected: number;
  notificationsSent: number;
  detectionAccuracy: number;
  averageResponseTime: number;
  uptime: number;
  dataProcessingRate: number;
}

export interface ActivityLogEntry {
  id: string;
  timestamp: number;
  type: 'vehicle_added' | 'vehicle_removed' | 'pothole_detected' |
        'notification_sent' | 'simulation_started' | 'simulation_stopped' | 'ticket_created';
  message: string;
  data?: any;
}
