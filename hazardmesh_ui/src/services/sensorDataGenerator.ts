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
      location: { ...vehicle.position },
      speed: vehicle.speed,
      vibration,
      accelerometer: {
        x: (Math.random() - 0.5) * 2,
        y: nearPothole ? -3 - Math.random() * 2 : (Math.random() - 0.5) * 2,
        z: 9.8 + (Math.random() - 0.5) * 0.5,
      },
      gyroscope: {
        pitch: nearPothole ? 2 + Math.random() * 2 : (Math.random() - 0.5) * 2,
        roll: (Math.random() - 0.5) * 2,
        yaw: (Math.random() - 0.5) * 2,
      },
    };
  }
  
  generateAnomalousData(vehicle: Vehicle): SensorData {
    return this.generateSensorData(vehicle, true);
  }
  
  validateSensorData(data: SensorData): boolean {
    return (
      data.vibration >= 0 && data.vibration <= 100 &&
      data.speed >= 0 && data.speed <= 120 &&
      Math.abs(data.accelerometer.x) <= 10 &&
      Math.abs(data.accelerometer.y) <= 10 &&
      Math.abs(data.accelerometer.z) <= 15
    );
  }
}
