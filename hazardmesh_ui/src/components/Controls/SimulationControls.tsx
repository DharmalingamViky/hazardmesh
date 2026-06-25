import { Play, Pause, Square, Plus, Minus, Zap } from 'lucide-react';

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
}

export const SimulationControls = ({
  isRunning,
  isPaused,
  speed,
  vehicleCount,
  onStart,
  onStop,
  onPause,
  onSpeedChange,
  onAddVehicle,
  onRemoveVehicle,
}: SimulationControlsProps) => {
  return (
    <div className="h-full flex flex-col p-6 bg-gray-800">
      <h3 className="text-xl font-bold text-white mb-6">Simulation Controls</h3>
      
      <div className="space-y-6">
        {/* Main Controls */}
        <div>
          <p className="text-sm text-gray-400 mb-2">Simulation</p>
          <div className="flex gap-2">
            {!isRunning ? (
              <button
                onClick={onStart}
                className="flex-1 bg-green-600 hover:bg-green-700 text-white px-4 py-3 rounded-lg flex items-center justify-center gap-2 transition-colors"
              >
                <Play size={20} />
                Start
              </button>
            ) : (
              <>
                <button
                  onClick={onPause}
                  className="flex-1 bg-yellow-600 hover:bg-yellow-700 text-white px-4 py-3 rounded-lg flex items-center justify-center gap-2 transition-colors"
                >
                  <Pause size={20} />
                  {isPaused ? 'Resume' : 'Pause'}
                </button>
                <button
                  onClick={onStop}
                  className="flex-1 bg-red-600 hover:bg-red-700 text-white px-4 py-3 rounded-lg flex items-center justify-center gap-2 transition-colors"
                >
                  <Square size={20} />
                  Stop
                </button>
              </>
            )}
          </div>
        </div>
        
        {/* Speed Control */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm text-gray-400">Speed</p>
            <div className="flex items-center gap-1">
              <Zap size={16} className="text-yellow-400" />
              <span className="text-white font-bold">{speed}x</span>
            </div>
          </div>
          <input
            type="range"
            min="1"
            max="10"
            value={speed}
            onChange={(e) => onSpeedChange(Number(e.target.value))}
            className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-electric-blue"
            disabled={!isRunning}
          />
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>1x</span>
            <span>5x</span>
            <span>10x</span>
          </div>
        </div>
        
        {/* Vehicle Management */}
        <div>
          <p className="text-sm text-gray-400 mb-2">Vehicles ({vehicleCount})</p>
          <div className="flex gap-2">
            <button
              onClick={onAddVehicle}
              disabled={!isRunning || vehicleCount >= 50}
              className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white px-4 py-3 rounded-lg flex items-center justify-center gap-2 transition-colors"
            >
              <Plus size={20} />
              Add Vehicle
            </button>
            <button
              onClick={onRemoveVehicle}
              disabled={!isRunning || vehicleCount === 0}
              className="flex-1 bg-gray-600 hover:bg-gray-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white px-4 py-3 rounded-lg flex items-center justify-center gap-2 transition-colors"
            >
              <Minus size={20} />
              Remove
            </button>
          </div>
        </div>
        
        {/* Info */}
        <div className="bg-gray-700 p-4 rounded-lg">
          <h4 className="text-sm font-semibold text-white mb-2">Quick Tips</h4>
          <ul className="text-xs text-gray-300 space-y-1">
            <li>• Start simulation to see vehicles on map</li>
            <li>• Increase speed for faster detection</li>
            <li>• Add more vehicles for more data</li>
            <li>• Watch potholes appear in real-time</li>
          </ul>
        </div>
      </div>
    </div>
  );
};
