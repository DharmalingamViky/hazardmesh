import { Statistics, ActivityLogEntry } from '../../types/simulation';
import { Car, AlertTriangle, Bell, Target, Clock, TrendingUp } from 'lucide-react';
import { formatDuration } from '../../utils/helpers';

interface StatisticsPanelProps {
  statistics: Statistics;
  activityLog: ActivityLogEntry[];
}

export const StatisticsPanel = ({ statistics, activityLog }: StatisticsPanelProps) => {
  const metrics = [
    { label: 'Active Vehicles', value: statistics.activeVehicles, icon: Car, color: 'text-blue-400' },
    { label: 'Potholes Detected', value: statistics.potholesDetected, icon: AlertTriangle, color: 'text-red-400' },
    { label: 'Notifications Sent', value: statistics.notificationsSent, icon: Bell, color: 'text-orange-400' },
    { label: 'Detection Accuracy', value: `${statistics.detectionAccuracy}%`, icon: Target, color: 'text-green-400' },
    { label: 'Avg Response Time', value: `${statistics.averageResponseTime}ms`, icon: Clock, color: 'text-purple-400' },
    { label: 'Data Rate', value: `${statistics.dataProcessingRate}/s`, icon: TrendingUp, color: 'text-cyan-400' },
  ];
  
  return (
    <div className="h-full flex flex-col p-6 bg-gray-800 overflow-hidden">
      <h3 className="text-xl font-bold text-white mb-4">Statistics Dashboard</h3>
      
      <div className="grid grid-cols-2 gap-3 mb-4">
        {metrics.map((metric, index) => (
          <div key={index} className="bg-gray-700 p-3 rounded-lg">
            <div className="flex items-center justify-between mb-1">
              <p className="text-xs text-gray-400">{metric.label}</p>
              <metric.icon className={`w-4 h-4 ${metric.color}`} />
            </div>
            <p className="text-xl font-bold text-white">{metric.value}</p>
          </div>
        ))}
      </div>
      
      <div className="flex-1 bg-gray-700 rounded-lg p-3 overflow-hidden flex flex-col">
        <div className="flex items-center justify-between mb-2">
          <h4 className="text-sm font-semibold text-white">Activity Log</h4>
          <p className="text-xs text-gray-400">
            Uptime: {formatDuration(statistics.uptime)}
          </p>
        </div>
        <div className="flex-1 overflow-y-auto space-y-1">
          {activityLog.slice(0, 10).map((entry) => (
            <div key={entry.id} className="text-xs text-gray-300 py-1 border-b border-gray-600">
              <span className="text-gray-500">{new Date(entry.timestamp).toLocaleTimeString()}</span>
              {' - '}
              <span>{entry.message}</span>
            </div>
          ))}
          {activityLog.length === 0 && (
            <p className="text-xs text-gray-500 text-center py-4">No activity yet</p>
          )}
        </div>
      </div>
    </div>
  );
};
