import { useSimulation } from './hooks/useSimulation';
import { MapView } from './components/Map/MapContainer';
import { FlowVisualization } from './components/FlowDiagram/FlowVisualization';
import { StatisticsPanel } from './components/Dashboard/StatisticsPanel';
import { SimulationControls } from './components/Controls/SimulationControls';
import { Toast } from './components/Notifications/Toast';

function App() {
  const {
    state,
    notifications,
    dismissNotification,
    startSimulation,
    stopSimulation,
    pauseSimulation,
    setSpeed,
    addVehicle,
    removeVehicle,
  } = useSimulation();

  return (
    <div className="h-screen bg-gray-900 text-white flex flex-col">
      {/* Toast Notifications */}
      <Toast notifications={notifications} onDismiss={dismissNotification} />
      
      {/* Header */}
      <header className="bg-brand-blue p-4 shadow-lg">
        <div className="container mx-auto">
          <h1 className="text-3xl font-bold">🚗 HazardMesh</h1>
          <p className="text-sm text-gray-300">Real-time Pothole Detection System - Bangalore</p>
        </div>
      </header>

      {/* Main Content Grid */}
      <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-4 p-4 overflow-hidden">
        {/* Top Left - Map */}
        <div className="bg-gray-800 rounded-lg overflow-hidden shadow-xl">
          <div className="h-8 bg-gray-700 px-4 flex items-center">
            <h2 className="text-sm font-semibold">Bangalore Map View</h2>
          </div>
          <div className="h-[calc(100%-2rem)]">
            <MapView vehicles={state.vehicles} potholes={state.potholes} />
          </div>
        </div>

        {/* Top Right - Flow Diagram */}
        <div className="bg-gray-800 rounded-lg overflow-hidden shadow-xl">
          <FlowVisualization
            isActive={state.isRunning && !state.isPaused}
            statistics={{
              totalSensorData: state.statistics.totalSensorData,
              potholesDetected: state.statistics.potholesDetected,
              notificationsSent: state.statistics.notificationsSent,
            }}
          />
        </div>

        {/* Bottom Left - Statistics */}
        <div className="bg-gray-800 rounded-lg overflow-hidden shadow-xl">
          <StatisticsPanel
            statistics={state.statistics}
            activityLog={state.activityLog}
          />
        </div>

        {/* Bottom Right - Controls */}
        <div className="bg-gray-800 rounded-lg overflow-hidden shadow-xl">
          <SimulationControls
            isRunning={state.isRunning}
            isPaused={state.isPaused}
            speed={state.speed}
            vehicleCount={state.vehicles.length}
            onStart={startSimulation}
            onStop={stopSimulation}
            onPause={pauseSimulation}
            onSpeedChange={setSpeed}
            onAddVehicle={addVehicle}
            onRemoveVehicle={removeVehicle}
          />
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gray-800 p-2 text-center text-xs text-gray-400">
        <p>Powered by Confluent Cloud | Confluent Cloud Hackathon 2026</p>
      </footer>
    </div>
  );
}

export default App;
