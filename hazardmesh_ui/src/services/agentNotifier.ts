import { Pothole } from '../types/pothole';

export class AgentNotifier {
  private notificationHistory: Array<{
    potholeId: string;
    timestamp: number;
    status: 'sent' | 'failed';
  }> = [];
  
  private notificationDelay = 500; // ms
  
  async sendNotification(pothole: Pothole): Promise<{ success: boolean; ticketId: string }> {
    // Simulate API call delay
    await new Promise(resolve => setTimeout(resolve, this.notificationDelay));
    
    // Generate ticket ID
    const ticketId = `TICKET-BLR-${Date.now()}-${Math.random().toString(36).substr(2, 6).toUpperCase()}`;
    
    const notification = {
      potholeId: pothole.id,
      timestamp: Date.now(),
      status: 'sent' as const,
      ticketId,
    };
    
    this.notificationHistory.push(notification);
    
    console.log('🎫 Ticket Created & Notification Sent:', {
      ticketId,
      location: `${pothole.location.lat.toFixed(4)}, ${pothole.location.lng.toFixed(4)}`,
      severity: pothole.severity,
      confidence: `${pothole.confidence.toFixed(1)}%`,
      timestamp: new Date(pothole.detectedAt).toISOString(),
      status: 'Submitted to Authorities',
    });
    
    return { success: true, ticketId };
  }
  
  getNotificationHistory(): Array<{
    potholeId: string;
    timestamp: number;
    status: 'sent' | 'failed';
  }> {
    return [...this.notificationHistory];
  }
  
  setNotificationDelay(delayMs: number): void {
    this.notificationDelay = delayMs;
  }
}
