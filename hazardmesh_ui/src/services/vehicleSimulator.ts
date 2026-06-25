import { Vehicle } from '../types/vehicle';
import { getRandomRoute } from '../utils/bangaloreData';
import { generateId, interpolatePosition, calculateDistance } from '../utils/helpers';

export class VehicleSimulator {
  private vehicles: Map<string, Vehicle> = new Map();
  
  createVehicle(): Vehicle {
    const id = generateId('HM-BLR');
    const route = getRandomRoute();
    
    const vehicle: Vehicle = {
      id,
      position: { ...route[0] },
      speed: 30 + Math.random() * 30, // 30-60 km/h
      route: [...route],
      currentRouteIndex: 0,
      isActive: true,
      color: `hsl(${Math.random() * 360}, 70%, 50%)`,
      lastSensorEmission: Date.now(),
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
    
    // Get current and next waypoint
    const currentWaypoint = vehicle.route[vehicle.currentRouteIndex];
    const nextWaypoint = vehicle.route[(vehicle.currentRouteIndex + 1) % vehicle.route.length];
    
    // Calculate distance to next waypoint
    const distanceToNext = calculateDistance(
      currentWaypoint.lat,
      currentWaypoint.lng,
      nextWaypoint.lat,
      nextWaypoint.lng
    );
    
    // Calculate progress (0 to 1)
    const progress = Math.min(distance / distanceToNext, 1);
    
    // Interpolate position
    vehicle.position = interpolatePosition(currentWaypoint, nextWaypoint, progress);
    
    // Move to next waypoint if reached
    if (progress >= 1) {
      vehicle.currentRouteIndex = (vehicle.currentRouteIndex + 1) % vehicle.route.length;
    }
    
    return vehicle;
  }
  
  removeVehicle(vehicleId: string): void {
    this.vehicles.delete(vehicleId);
  }
  
  getAllVehicles(): Vehicle[] {
    return Array.from(this.vehicles.values());
  }
  
  isNearLocation(vehicleId: string, location: { lat: number; lng: number }, threshold: number): boolean {
    const vehicle = this.vehicles.get(vehicleId);
    if (!vehicle) return false;
    
    const distance = calculateDistance(
      vehicle.position.lat,
      vehicle.position.lng,
      location.lat,
      location.lng
    );
    
    return distance < threshold;
  }
}
