import { motion } from 'framer-motion';
import { Car, Cloud, Brain, Radio, Building2 } from 'lucide-react';

interface FlowVisualizationProps {
  isActive: boolean;
  statistics: {
    totalSensorData: number;
    potholesDetected: number;
    notificationsSent: number;
  };
}

export const FlowVisualization = ({ isActive, statistics }: FlowVisualizationProps) => {
  const stages = [
    { id: 'sensor', label: 'Vehicle Sensors', icon: Car, color: '#003478' },
    { id: 'confluent', label: 'Confluent Cloud', icon: Cloud, color: '#00B0FF' },
    { id: 'ml', label: 'ML Model', icon: Brain, color: '#4CAF50' },
    { id: 'agent', label: 'Agent System', icon: Radio, color: '#FF9800' },
    { id: 'authority', label: 'Authorities', icon: Building2, color: '#F44336' },
  ];
  
  return (
    <div className="h-full flex flex-col items-center justify-center p-6 bg-gray-800">
      <h3 className="text-xl font-bold text-white mb-6">Data Flow Pipeline</h3>
      
      <div className="flex items-center justify-between w-full max-w-4xl">
        {stages.map((stage, index) => (
          <div key={stage.id} className="flex items-center">
            <motion.div
              className="flex flex-col items-center"
              animate={isActive ? { scale: [1, 1.1, 1] } : {}}
              transition={{ duration: 2, repeat: Infinity, delay: index * 0.4 }}
            >
              <div
                className="w-16 h-16 rounded-full flex items-center justify-center mb-2"
                style={{ backgroundColor: stage.color }}
              >
                <stage.icon className="w-8 h-8 text-white" />
              </div>
              <p className="text-xs text-white text-center max-w-[80px]">{stage.label}</p>
              {stage.id === 'sensor' && (
                <p className="text-xs text-gray-400 mt-1">{statistics.totalSensorData}</p>
              )}
              {stage.id === 'ml' && (
                <p className="text-xs text-gray-400 mt-1">{statistics.potholesDetected}</p>
              )}
              {stage.id === 'authority' && (
                <p className="text-xs text-gray-400 mt-1">{statistics.notificationsSent}</p>
              )}
            </motion.div>
            
            {index < stages.length - 1 && (
              <div className="relative mx-4">
                <div className="w-16 h-1 bg-gray-600"></div>
                {isActive && (
                  <motion.div
                    className="absolute top-0 left-0 w-2 h-2 bg-electric-blue rounded-full"
                    animate={{ x: [0, 64] }}
                    transition={{
                      duration: 1,
                      repeat: Infinity,
                      delay: index * 0.4,
                      ease: "linear"
                    }}
                  />
                )}
              </div>
            )}
          </div>
        ))}
      </div>
      
      <div className="mt-8 grid grid-cols-3 gap-4 w-full max-w-2xl">
        <div className="bg-gray-700 p-3 rounded">
          <p className="text-xs text-gray-400">Streaming Rate</p>
          <p className="text-lg font-bold text-white">{isActive ? '~10/sec' : '0/sec'}</p>
        </div>
        <div className="bg-gray-700 p-3 rounded">
          <p className="text-xs text-gray-400">Processing</p>
          <p className="text-lg font-bold text-green-400">{isActive ? 'Active' : 'Idle'}</p>
        </div>
        <div className="bg-gray-700 p-3 rounded">
          <p className="text-xs text-gray-400">Latency</p>
          <p className="text-lg font-bold text-white">{"< 2s"}</p>
        </div>
      </div>
    </div>
  );
};
