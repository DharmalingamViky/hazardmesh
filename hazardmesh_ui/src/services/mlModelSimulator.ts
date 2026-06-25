import { SensorData } from '../types/vehicle';
import { Pothole } from '../types/pothole';
import { generateId } from '../utils/helpers';

export class MLModelSimulator {
  private detectionThreshold = 70;
  private totalAnalyzed = 0;
  private totalDetected = 0;
  
  analyzeSensorData(sensorData: SensorData): { 
    isPothole: boolean; 
    confidence: number;
    severity: 'low' | 'medium' | 'high';
  } {
    this.totalAnalyzed++;
    
    const { vibration, speed, accelerometer } = sensorData;
    
    // Detection logic based on multiple factors
    const vibrationScore = vibration / 100;
    const speedScore = speed < 40 ? 1 : speed < 50 ? 0.7 : 0.5;
    const accelScore = Math.abs(accelerometer.y) > 2 ? 1 : Math.abs(accelerometer.y) > 1 ? 0.7 : 0.5;
    
    // Calculate confidence (0-100)
    const confidence = (vibrationScore * 0.5 + speedScore * 0.3 + accelScore * 0.2) * 100;
    const isPothole = confidence > this.detectionThreshold;
    
    if (isPothole) {
      this.totalDetected++;
    }
    
    // Determine severity
    let severity: 'low' | 'medium' | 'high' = 'low';
    if (confidence > 90) severity = 'high';
    else if (confidence > 80) severity = 'medium';
    
    return { isPothole, confidence, severity };
  }
  
  createPotholeDetection(
    sensorData: SensorData, 
    confidence: number, 
    severity: 'low' | 'medium' | 'high'
  ): Pothole {
    return {
      id: generateId('POTHOLE'),
      location: { ...sensorData.location },
      detectedAt: sensorData.timestamp,
      confidence,
      severity,
      reportedBy: [sensorData.vehicleId],
      notificationSent: false,
    };
  }
  
  setDetectionThreshold(threshold: number): void {
    this.detectionThreshold = threshold;
  }
  
  getModelStats(): {
    totalAnalyzed: number;
    totalDetected: number;
    accuracy: number;
  } {
    return {
      totalAnalyzed: this.totalAnalyzed,
      totalDetected: this.totalDetected,
      accuracy: 92, // Simulated accuracy
    };
  }
}
