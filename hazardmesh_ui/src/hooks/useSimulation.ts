import { useState, useEffect, useCallback, useRef } from 'react';
import { SimulationState, ActivityLogEntry } from '../types/simulation';
import { VehicleSimulator } from '../services/vehicleSimulator';
import { SensorDataGenerator } from '../services/sensorDataGenerator';
import { MLModelSimulator } from '../services/mlModelSimulator';
import { AgentNotifier } from '../services/agentNotifier';
import { isNearHotspot } from '../utils/bangaloreData';
import { generateId } from '../utils/helpers';
import { ToastNotification } from '../components/Notifications/Toast';

const INITIAL_STATE: SimulationState = {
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
    uptime: 0,
    dataProcessingRate: 0,
  },
  sensorDataHistory: [],
  activityLog: [],
};

export const useSimulation = () => {
  const [state, setState] = useState<SimulationState>(INITIAL_STATE);
  const [notifications, setNotifications] = useState<ToastNotification[]>([]);
  const vehicleSimulator = useRef(new VehicleSimulator());
  const sensorGenerator = useRef(new SensorDataGenerator());
  const mlModel = useRef(new MLModelSimulator());
  const agentNotifier = useRef(new AgentNotifier());
  const startTimeRef = useRef<number>(0);
  
  const addNotification = useCallback((
    type: ToastNotification['type'],
    title: string,
    message: string
  ) => {
    const notification: ToastNotification = {
      id: generateId('NOTIF'),
      type,
      title,
      message,
      timestamp: Date.now(),
    };
    setNotifications(prev => [...prev, notification]);
  }, []);
  
  const dismissNotification = useCallback((id: string) => {
    setNotifications(prev => prev.filter(n => n.id !== id));
  }, []);
  
  const addActivityLog = useCallback((
    type: ActivityLogEntry['type'],
    message: string,
    data?: any
  ) => {
    setState(prev => ({
      ...prev,
      activityLog: [
        {
          id: generateId('LOG'),
          timestamp: Date.now(),
          type,
          message,
          data,
        },
        ...prev.activityLog.slice(0, 49), // Keep last 50 entries
      ],
    }));
  }, []);
  
  const startSimulation = useCallback(() => {
    startTimeRef.current = Date.now();
    
    // Create initial vehicles
    const initialVehicles = [];
    for (let i = 0; i < 5; i++) {
      initialVehicles.push(vehicleSimulator.current.createVehicle());
    }
    
    setState(prev => ({
      ...prev,
      isRunning: true,
      isPaused: false,
      vehicles: initialVehicles,
      statistics: {
        ...prev.statistics,
        activeVehicles: initialVehicles.length,
      },
    }));
    
    addActivityLog('simulation_started', 'Simulation started with 5 vehicles');
  }, [addActivityLog]);
  
  const stopSimulation = useCallback(() => {
    setState(prev => ({
      ...INITIAL_STATE,
      activityLog: prev.activityLog,
    }));
    addActivityLog('simulation_stopped', 'Simulation stopped');
  }, [addActivityLog]);
  
  const pauseSimulation = useCallback(() => {
    setState(prev => ({ ...prev, isPaused: !prev.isPaused }));
  }, []);
  
  const setSpeed = useCallback((speed: number) => {
    setState(prev => ({ ...prev, speed }));
  }, []);
  
  const addVehicle = useCallback(() => {
    const newVehicle = vehicleSimulator.current.createVehicle();
    setState(prev => ({
      ...prev,
      vehicles: [...prev.vehicles, newVehicle],
      statistics: {
        ...prev.statistics,
        activeVehicles: prev.vehicles.length + 1,
      },
    }));
    addActivityLog('vehicle_added', `Vehicle ${newVehicle.id} added to simulation`);
  }, [addActivityLog]);
  
  const removeVehicle = useCallback(() => {
    setState(prev => {
      if (prev.vehicles.length === 0) return prev;
      const vehicleToRemove = prev.vehicles[prev.vehicles.length - 1];
      vehicleSimulator.current.removeVehicle(vehicleToRemove.id);
      
      return {
        ...prev,
        vehicles: prev.vehicles.slice(0, -1),
        statistics: {
          ...prev.statistics,
          activeVehicles: prev.vehicles.length - 1,
        },
      };
    });
  }, []);
  
  // Main simulation loop
  useEffect(() => {
    if (!state.isRunning || state.isPaused) return;
    
    const interval = setInterval(() => {
      const deltaTime = 100 * state.speed; // Adjust based on speed multiplier
      
      setState(prev => {
        const updatedVehicles = prev.vehicles.map(vehicle => {
          // Update vehicle position
          const updated = vehicleSimulator.current.updateVehiclePosition(vehicle.id, deltaTime);
          if (!updated) return vehicle;
          
          // Generate sensor data
          const nearHotspot = isNearHotspot(updated.position.lat, updated.position.lng);
          const sensorData = sensorGenerator.current.generateSensorData(updated, nearHotspot);
          
          // Analyze with ML model
          const analysis = mlModel.current.analyzeSensorData(sensorData);
          
          // Detect pothole
          if (analysis.isPothole && nearHotspot) {
            const existingPothole = prev.potholes.find(p => 
              Math.abs(p.location.lat - sensorData.location.lat) < 0.001 &&
              Math.abs(p.location.lng - sensorData.location.lng) < 0.001
            );
            
            if (!existingPothole) {
              const newPothole = mlModel.current.createPotholeDetection(
                sensorData,
                analysis.confidence,
                analysis.severity
              );
              
              // Send notification and create ticket
              agentNotifier.current.sendNotification(newPothole).then((result) => {
                setState(s => ({
                  ...s,
                  potholes: s.potholes.map(p =>
                    p.id === newPothole.id
                      ? {
                          ...p,
                          notificationSent: true,
                          notificationTimestamp: Date.now(),
                          ticketId: result.ticketId,
                          ticketStatus: 'submitted'
                        }
                      : p
                  ),
                  statistics: {
                    ...s.statistics,
                    notificationsSent: s.statistics.notificationsSent + 1,
                  },
                }));
                
                // Add activity log for ticket creation
                addActivityLog(
                  'ticket_created',
                  `🎫 Ticket ${result.ticketId} created and submitted to authorities`,
                  { ticketId: result.ticketId, location: `${sensorData.location.lat.toFixed(4)}, ${sensorData.location.lng.toFixed(4)}` }
                );
                
                // Show toast notification for ticket creation
                addNotification(
                  'ticket',
                  '✅ Ticket Created',
                  `${result.ticketId} submitted to authorities`
                );
              });
              
              prev.potholes.push(newPothole);
              
              addActivityLog(
                'pothole_detected',
                `🚨 Pothole detected at ${sensorData.location.lat.toFixed(4)}, ${sensorData.location.lng.toFixed(4)} (${analysis.severity} severity)`,
                { confidence: analysis.confidence, severity: analysis.severity }
              );
              
              // Show toast notification for pothole detection
              addNotification(
                'pothole',
                '🚨 Pothole Detected!',
                `${analysis.severity.toUpperCase()} severity at ${sensorData.location.lat.toFixed(4)}, ${sensorData.location.lng.toFixed(4)}`
              );
            }
          }
          
          return updated;
        });
        
        const uptime = Date.now() - startTimeRef.current;
        
        return {
          ...prev,
          vehicles: updatedVehicles,
          statistics: {
            ...prev.statistics,
            totalSensorData: prev.statistics.totalSensorData + updatedVehicles.length,
            potholesDetected: prev.potholes.length,
            uptime,
            dataProcessingRate: Math.round((prev.statistics.totalSensorData / uptime) * 1000),
          },
          sensorDataHistory: prev.sensorDataHistory.slice(-100), // Keep last 100
        };
      });
    }, 100);
    
    return () => clearInterval(interval);
  }, [state.isRunning, state.isPaused, state.speed, addActivityLog]);
  
  return {
    state,
    notifications,
    dismissNotification,
    startSimulation,
    stopSimulation,
    pauseSimulation,
    setSpeed,
    addVehicle,
    removeVehicle,
  };
};
