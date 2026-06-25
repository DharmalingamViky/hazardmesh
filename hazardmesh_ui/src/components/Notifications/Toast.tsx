import { useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, X, CheckCircle } from 'lucide-react';

export interface ToastNotification {
  id: string;
  type: 'pothole' | 'ticket' | 'success' | 'error';
  title: string;
  message: string;
  timestamp: number;
}

interface ToastProps {
  notifications: ToastNotification[];
  onDismiss: (id: string) => void;
}

export const Toast = ({ notifications, onDismiss }: ToastProps) => {
  useEffect(() => {
    notifications.forEach((notification) => {
      const timer = setTimeout(() => {
        onDismiss(notification.id);
      }, 3000);

      return () => clearTimeout(timer);
    });
  }, [notifications, onDismiss]);

  const getIcon = (type: string) => {
    switch (type) {
      case 'pothole':
        return <AlertTriangle className="w-5 h-5 text-red-500" />;
      case 'ticket':
      case 'success':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      default:
        return <AlertTriangle className="w-5 h-5 text-yellow-500" />;
    }
  };

  const getBgColor = (type: string) => {
    switch (type) {
      case 'pothole':
        return 'bg-red-900 border-red-500';
      case 'ticket':
      case 'success':
        return 'bg-green-900 border-green-500';
      default:
        return 'bg-yellow-900 border-yellow-500';
    }
  };

  return (
    <div className="fixed top-20 right-4 z-50 space-y-2 max-w-sm">
      <AnimatePresence>
        {notifications.map((notification) => (
          <motion.div
            key={notification.id}
            initial={{ opacity: 0, x: 100, scale: 0.8 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            exit={{ opacity: 0, x: 100, scale: 0.8 }}
            transition={{ duration: 0.3 }}
            className={`${getBgColor(notification.type)} border-l-4 rounded-lg shadow-2xl p-4 flex items-start gap-3`}
          >
            <div className="flex-shrink-0 mt-0.5">
              {getIcon(notification.type)}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-white">
                {notification.title}
              </p>
              <p className="text-xs text-gray-300 mt-1">
                {notification.message}
              </p>
            </div>
            <button
              onClick={() => onDismiss(notification.id)}
              className="flex-shrink-0 text-gray-400 hover:text-white transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
};

// Made with Bob
