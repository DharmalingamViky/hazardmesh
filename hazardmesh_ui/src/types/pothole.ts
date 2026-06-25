export interface Pothole {
  id: string;
  location: { lat: number; lng: number };
  detectedAt: number;
  confidence: number;
  severity: 'low' | 'medium' | 'high';
  reportedBy: string[];
  notificationSent: boolean;
  notificationTimestamp?: number;
  ticketId?: string;
  ticketStatus?: 'submitted' | 'acknowledged' | 'in_progress' | 'resolved';
}
